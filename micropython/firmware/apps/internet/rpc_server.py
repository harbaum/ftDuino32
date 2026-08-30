# rpc_server.py - Robo Pro Coding server

# TODO:
# import time -> import fischertechnik.time as time

import socket, json, time, os, sys

try:
    import network
except:
    pass

try:
    import asyncio
except:
    import uasyncio as asyncio

def log(*args, **kwargs):
    print(*args, *kwargs)

class rpc_project():
    def __init__(self):
        self.files = { }

    def check(self, name):
        log("check({0})".format(name))
        try:
            os.stat("/workspaces/"+name)
            return True
        except:
            return False

    def mkdirs(self, dirs):
        for i in range(len(dirs)):
            dir = "/"+("/".join(dirs[:i+1]))
            try:
                os.stat(dir)
            except:
                # does not exist, create it
                os.mkdir(dir)

    def write_file(self, name, data):
        log("Writing to", name);
        self.mkdirs(name.split("/")[1:-1])
        with open(name, "w") as f:
            f.write(data)

    def save(self, name):
        log("save({0})".format(name))

        path = "/workspaces/"+name+"/"

        for f in self.files:
            self.write_file(path+f, self.files[f])

        return True    

    def load_from_multipart(self, boundary, payload):    
        self.files = {}
    
        # split entire payload in lines and process them
        # individually
        raw_files = [ ]
        data = None
        payload = payload.replace("\r","")
        for line in payload.split("\n"):
            if line.startswith("--"+boundary):
                if data != None:
                    raw_files.append(data)
                    data = None
                if not line.startswith("--"+boundary+"--"):
                    data = [ ]
            else:
                # normal payload line
                if data != None:
                    data.append(line)

        # we now have a set of header lines and content for each file
        for f in raw_files:
            # split headers and content
            tags = { }
            # content begins after first empty line
            if f.index("") >= 0:
                # parse headers
                for h in f[:f.index("")]:                                                
                    if ":" in h:
                        key = h.split(":", 1)[0].strip()
                        val = h.split(":", 1)[1].strip("\" ")
    
                        if key == "Content-Disposition":                                
                            for vp in val.split(";")[1:]:
                                cd_key = vp.split("=")[0].strip()
                                cd_val = vp.split("=")[1].strip("\" ")
                                tags[cd_key] = cd_val
                        elif key == "Content-Type":
                            tags["type"] = val
                            
                content = "\n".join(f[f.index("")+1:])
    
                # check for valid file
                if "filename" in tags and "type" in tags and tags["type"] == 'application/octet-stream':
                    # no absolute paths, please
                    if tags["filename"].startswith("/"):
                        tags["filename"] = tags["filename"][1:]
    
                    self.files[tags["filename"]] = content
    
class rpcc_stream():
    def __init__(self):
        pass

    async def init(self, reader, writer):
        await writer.awrite('HTTP/1.0 200 OK\n')
        await writer.awrite('Content-Type: text/event-stream\n')
        await writer.awrite('Access-Control-Allow-Headers: *\n')
        await writer.awrite('Access-Control-Allow-Methods: *\n')
        await writer.awrite('Access-Control-Allow-Credentials: true\n')
        await writer.awrite('Access-Control-Allow-Origin: *\n\n')    
        self.reader = reader
        self.writer = writer

    async def send(self, obj):
        if not self.writer: return False

        try:
            await self.writer.awrite(("data: " + json.dumps(obj) + "\n\n").encode("utf8"))
        except:
            log("stream.send() failed")    
            return False

        return True       

    async def text(self, msg):
        return await self.send( [ { "type": "text", "data": [ msg ] } ] )

    async def clear(self):
        return await self.send( [ { "type": "clear" } ] )

    async def value(self, values):
        # expects a dict with port names as keys and their values
        # names can be I1 - I8 ... or C1 - C4
        obj = [ ]
        for v in values: obj.append( { "name": v, "value": values[v] } )
        await self.send(obj)

    # not implemented and exact use unknown: types "started" and "finished"        

    async def close(self):
        log("TODO: CLOSE!!!")
        self.conn.close()
        self.conn = None

class rpcc_runner():
    def __init__(self, cb):
        self.cb = cb
        self.running = False

    def check(self):
        if self.stop_requested:
            self.stop_requested = False
            raise Exception("Stopped by STOP command")            

#    def print(self, s, **kwargs):
#        # TODO: handle kwargs, although rpcc doesn't use them
#        print(s)
#        self.cb(s)

        # self.check()

    def execute(self, code):        
        self.stop_requested = False
        self.running = True
        try:
            # run code with custom print method
#            exec(code, { "print": self.print } )            
            self.cb("Program execution ended normally")
        except Exception as e:
            log("Exception during program execution: " + str(e))
            self.cb(e)

        self.running = False

    def stop(self):
        log("stopping")
        self.stop_requested = True

    def run(self, name):
        os.chdir("/workspaces/"+name)

        with open(name+".py") as f:
            # start with uasyncio
            log("Exec", name) # f.read())
            # _thread.start_new_thread( self.execute, ( f.read(), ) ) 

class rpcc():
    GET = 0
    POST = 1
    DELETE = 2
    OPTIONS = 3
    PATCH = 4

    def __init__(self):
        self.console = None
        self.runner = None
        self.reboot = None

    async def start(self, port=8080):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
        addr = socket.getaddrinfo("0.0.0.0", port)[0][-1]    
        self.server_socket.bind(addr)
        self.server_socket.listen(5)

        try:
            for i in (network.AP_IF, network.STA_IF):
                wlan = network.WLAN(i)
                if wlan.active():
                    log("Web server started on {}:{}".format(wlan.ifconfig()[0], port))
        except:
            pass

        self.loop = asyncio.get_event_loop()
        self.conns = { }

        try:
            while True:
                yield asyncio.core._io_queue.queue_read(self.server_socket)
                csock, caddr = self.server_socket.accept()
                # log("Http connection from:", caddr)

                csock.setblocking(False)
                handler = self._handler(asyncio.StreamReader(csock),
                                        asyncio.StreamWriter(csock, {}))
                self.conns[id(csock)] = { "handler": handler, "data": b"" }
                
                self.loop.create_task(handler)

        except asyncio.CancelledError:
            return
        finally:
            self.server_socket.close()

    async def close(self, reader, writer):
        log("closing", id(reader.s), self.conns)

        if id(reader.s) in self.conns:
            self.conns.pop(id(reader.s))
        else:
            log("client not in conns!!!!")

        await reader.aclose()
        await writer.aclose()

    async def send_console(self, msg):
        if self.console:
            log("sending", msg)
            if not await self.console.text(msg):
                await self.console.close()
                self.console = None

    async def send_reply_code(self, reader, writer, code, ct, data):
        MSG = { 200: "OK", 404: "NOT FOUND" }
        if code in MSG: msg = MSG[code]
        else:           msg ="UNKNOWN"

        await writer.awrite("HTTP/1.0 "+str(code)+" "+msg+"\n")
        if ct != None: await writer.awrite('Content-Type: '+ct+'\n')
        await writer.awrite('Access-Control-Allow-Headers: *\n')
        await writer.awrite('Access-Control-Allow-Methods: *\n')
        await writer.awrite('Access-Control-Allow-Credentials: true\n')
        await writer.awrite('Access-Control-Allow-Origin: *\n')
        await writer.awrite('Connection: close\n\n')
        if data != None: await writer.awrite(json.dumps(data).encode())
        await self.close(reader, writer)

    async def send_reply_error(self, reader, writer, code):
        await self.send_reply_code(reader, writer, code, "text/html", "<html>ERROR: "+str(code)+"</html>")

    async def send_reply(self, reader, writer, data = None):
        await self.send_reply_code(reader, writer, 200, "application/json" if data != None else None, data)
        
    async def send_reply_empty(self, reader, writer):
        await self.send_reply(reader, writer, [])
    
    async def cmd_ping(self, reader, writer):
        await self.send_reply_empty(reader, writer)    
        return True

    async def cmd_controller(self, reader, writer, type, url, query, header, payload):
        log("CONTROLLER", url, query, payload)

        # handle controller/discovery
        if type == rpcc.GET and url[0].lower() == "discovery":
            log("DISCOVERY")
            await self.send_reply_empty(reader, writer)    
            return True

        # handle controller/interface-test
        if type == rpcc.POST and url[0].lower() == "interface-test" and len(url) == 2:
            if url[1].lower() == "start":
                log("TEST START")
                await self.send_reply_empty(reader, writer)    
                return True        
            if url[1].lower() == "stop":
                log("TEST STOP")
                await self.send_reply_empty(reader, writer)    
                return True

        if type == rpcc.PATCH and url[0].isdigit():
            log("PATCH CONTROLLER")   
            # PATCH controller/<no>/counters/<n>
            if len(url) == 3 and url[1].lower() == "counters":
                counter = int(url[2])
                log("COUNTERS", counter)
                await self.send_reply_empty(reader, writer)    
                return True

        if type == rpcc.POST and url[0].isdigit():
            log("POST CONTROLLER")   
            # POST controller/<no>
            if len(url) == 1:
                log("NO")   
                # TODO: return error if unsupported no is received        
                await self.send_reply_empty(reader, writer)    
                return True
    
            # POST controller/<no>/inputs
            if len(url) == 2 and url[1].lower() == "inputs":
                log("INPUTS", payload)
                await self.send_reply_empty(reader, writer)    
                return True

            # POST controller/<no>/counters
            if len(url) == 2 and url[1].lower() == "counters":
                log("COUNTERS", payload)
                await self.send_reply_empty(reader, writer)    
                return True

            # POST controller/<no>/servomotors/<n>
            if len(url) == 3 and url[1].lower() == "servomotors":
                motor = int(url[2])
                log("SERVOMOTORS", motor, payload)
                await self.send_reply_empty(reader, writer)    
                return True

            # POST controller/<no>/motors/<n>
            if len(url) == 3 and url[1].lower() == "motors":
                motor = int(url[2])
                log("MOTORS", motor, payload)
                await self.send_reply_empty(reader, writer)    
                return True

            # POST controller/<no>/outputs/<n>
            if len(url) == 3 and url[1].lower() == "outputs":
                output = int(url[2])
                log("OUTPUTS", output, payload)
                await self.send_reply_empty(reader, writer)    
                return True

        if type == rpcc.GET and url[0].lower() == "message-stream":
            # the controller message stream is being used for
            # the console output during runtime
            log("GET CONTROLLER MESSAGE-STREAM")
            self.console = rpcc_stream()
            await self.console.init(reader, writer)
            await self.console.clear()
            await self.console.text("Connected to Micropython on ftDuino32")
            return True
    
        if type == rpcc.GET and url[0].isdigit():
            log("GET CONTROLLER")
            if len(url) == 3 and url[2].lower() == "message-stream":
                # the io message streams are being used during the
                # interface test and carry input information
                # in json format
                log("MESSAGE-STREAM for", url[1])
                await self.send_reply_empty(reader, writer)    
                return True

        # everything unhandled is an error
        return False

    async def cmd_workspaces(self, reader, writer, type, url, query, header, payload):
        log("WORKSPACES", url, query, header)

        prj = rpc_project()
        if payload and 'Content-Type' in header:
            ct = header['Content-Type'].split(";")[0].strip()
            tags = { }
            for i in header['Content-Type'].split(";")[1:]:
                if len(i.strip().split("=")) > 1:
                    key = i.strip().split("=", 1)[0].strip().lower()
                    val = i.strip().split("=", 1)[1].strip()
                    tags[key] = val

            # we need a valid multipart form data to work with
            if ct == "multipart/form-data" and "boundary" in tags:
                prj.load_from_multipart(tags["boundary"], payload)
    
        if type == rpcc.POST and len(url) == 0 and "workspace_name" in query:
            log("CREATE NEW PROJECT", query["workspace_name"])
            prj.save(query["workspace_name"])
            await self.send_reply_empty(reader, writer)    
            return True

        if type == rpcc.GET and len(url) == 1:
            log("CHECK FOR PROJECT", url[0])
            # returning an error means "project does not exist"
            if prj.check(url[0]):
                await self.send_reply_empty(reader, writer)
            else:
                await self.send_reply_error(reader, writer, 404)

            return True
 
        if type == rpcc.DELETE and len(url) == 2 and url[1].lower() == "files":
            log("DELETE PROJECT FILES", url[0])
            await self.send_reply_empty(reader, writer)    
            return True        

        if type == rpcc.POST and len(url) == 2 and url[1].lower() == "files":
            log("UPDATE PROJECT FILES", url[0])
            prj.save(url[0])
            await self.send_reply_empty(reader, writer)    
            return True        

        return False

    async def cmd_application(self, reader, writer, type, url, query, header, payload):
        log("APPLICATION", url, query, payload)
    
        if type == rpcc.POST and len(url) == 2 and url[1].lower() == "start":
            log("RUN PROJECT", url[0])
            if self.console: self.console.text("Starting " + url[0])
            await self.send_reply_empty(reader, writer)

            # run app in background process
            self.runner = rpcc_runner(None if not self.console else self.console.text)
            self.runner.run(url[0])

            return True        

        return False

    async def cmd_stop(self, reader, writer):
        log("STOP")
        await self.send_reply_empty(reader, writer)    

        # stop any running application
        if self.runner:
            log("Stopping process")
            self.runner.stop()

        # TODO: close console connection if present?

        return True

    def unquote(self, string):
        bits = string.split('%')

        res = bits[0]
        for item in bits[1:]:
            res = res + chr(int(item[:2], 16)) + item[2:]

        return res

    async def cmd_remote(self, reader, writer, url):
        log("REMOTE", url)
        if len(url) > 1 and url[0].lower() == "send-command":
            log("VOICE:", self.unquote(url[1]))
            await self.send_reply_empty(reader, writer)        
            return True

        return False

    def parse_request(self, request):
        # parse request line    
        req_parts = request.split(" ")
        if len(req_parts) < 1: 
            log("invalid request line")
            return ( None, None, None )    

        # parse request type
        if req_parts[0].lower() == "get":
            type = rpcc.GET
        elif req_parts[0].lower() == "post":
            type = rpcc.POST
        elif req_parts[0].lower() == "delete":
            type = rpcc.DELETE
        elif req_parts[0].lower() == "options":
            type = rpcc.OPTIONS
        elif req_parts[0].lower() == "patch":
            type = rpcc.PATCH
        else:
            log("invalid request type", req_parts[0])
            return ( None, None, None )    

        # second part is url
        url = req_parts[1]

        # split url into url and query string if needed
        if "?" in url:
            query = "?".join(url.split("?")[1:])
            url = url.split("?")[0]

            # make query into dict
            q = { }
            for i in query.split("&"):
                i_p = i.split("=")
                if len(i_p) > 1:
                    q[i_p[0].strip()] = "=".join(i_p[1:]).strip()
            query = q
        else:
            query = None

        # split url in seperate parts
        url = url.split("/")

        # url needs to be at least /api/v1/<sth>
        if len(url) < 4 or url[0] != "" or url[1].lower() != "api" or url[2].lower() != "v1":
            log("url version mismatch", url)
            return ( None, None, None )    

        log("Request:", req_parts[0], req_parts[1])

        return ( type, url, query )    

    async def parse_header(self, reader, writer, header):
        # def parse_header(self, conn, header):
        # parse all header lines into a dict
        hdict = { }
        for l in header[1:]:
            hdict[l.split(":", 1)[0].strip()] = l.split(":", 1)[1].strip()

        # load payload if we have a content length
        payload = None       
        if 'Content-Length' in hdict and int(hdict['Content-Length']) > 0:
            log("Payload ", int(hdict['Content-Length']))
            payload = await reader.readexactly(int(hdict['Content-Length']))
            payload = payload.decode("utf-8")

            # if it's json payload, then parse it
            if 'Content-Type' in hdict and hdict['Content-Type'] == 'application/json':
                payload = json.loads(payload)

        return ( hdict, payload )

    async def handle_header(self, reader, writer, header):
        # log("parse header", header)

        # def handle_header(self, conn, header):
        # parse the request line
        type, url, query = self.parse_request(header[0])
        if type == None: return False  

        # parse the header and load payload if present
        header, payload = await self.parse_header(reader, writer, header)

        # split into commands
        if type == rpcc.OPTIONS:
            # we don't parse the options any further but just reply with ok
            # and all the cors headers
            self.send_reply(reader, writer)
            return True
        if type == rpcc.GET and url[3].lower() == "ping":
            return await self.cmd_ping(reader, writer)
        elif url[3].lower() == "controller" and len(url) > 4:
            return await self.cmd_controller(reader, writer, type, url[4:], query, header, payload)
        elif url[3].lower() == "workspaces" and len(url) > 3:
            return await self.cmd_workspaces(reader, writer, type, url[4:], query, header, payload)
        elif url[3].lower() == "application" and len(url) > 4:
            return await self.cmd_application(reader, writer, type, url[4:], query, header, payload)
        elif type == rpcc.POST and url[3].lower() == "remote" and len(url) > 5:
            return await self.cmd_remote(reader, writer, url[4:])
        elif type == rpcc.DELETE and url[3].lower() == "stop":
            return await self.cmd_stop(reader, writer)
    
        # dump more information about uhandled request
        log("url:", url)
        log("Header:", header)
        log("Payload:", payload)
    
        return False

    async def _handler(self, reader, writer):
        # first read the http header only
        header = []

        while True:
            try:
                line = await reader.readline()
            except Exception as e:
                log("read failed:", e);
                await self.close(reader, writer)
                return
            
            if not line or line == b'\r\n':
                break

            header.append(line.decode('utf-8').strip())
            
        if len(header) == 0:
            log("empty request??")
            await self.close(reader, writer)
            return

        if not await self.handle_header(reader, writer, header):
            print("========================= UNHANDLED ==============================")

rpcs = rpcc()

async def main():
    asyncio.create_task(rpcs.start())
    while True:
        # this is the place to run the code

        await asyncio.sleep(10)

try:
    asyncio.run(main())
except KeyboardInterrupt:
    log('Interrupted')
finally:
    log("shutting down")
    try:
        rpcs.server_socket.close()
    except:
        pass
        
    asyncio.new_event_loop()
    log("done")

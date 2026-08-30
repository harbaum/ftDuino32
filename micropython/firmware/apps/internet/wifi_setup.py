# wifi_setup.py - ftDuino32 network setup tool

import usocket as socket
import network, time

def scan():
    # start by scanning for networks
    sta = network.WLAN(network.STA_IF)
    
    if not sta.active():
        sta.active(True)
        aps = sta.scan()
        sta.active(False)   
    else:
        aps = sta.scan()

    networks = [ ]
    for nw in aps:
        ssid = nw[0].decode()

        if ssid != "" and not ssid in networks:
            networks.append(ssid)

    return sorted(networks)

ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid="ftDuino32-AP")

while ap.active() == False:
  pass

print("WiFi setup")
print("SSID: ftDuino32-AP")
print("IP:", ap.ifconfig()[0])

def save(wifi):
    WIFIFILE = "/ftduino32/wifi.txt"

    # load wifi information from file
    wifi_info = [ ]
    try:
        with open(WIFIFILE) as f:
            line = f.readline().strip()
            while line:
                # skip comments
                if line[0] != "#":
                    wi = line.split(";")
                    if len(wi) > 1: wifi_info.append(wi)
                line = f.readline().strip()
    except:
        wifi_info = None

    try:
        with open(WIFIFILE, "w") as f:
            f.write("# "+WIFIFILE+"\n")
            # write successful entry first
            f.write(";".join(wifi)+"\n")
            # write all other entries
            for w in wifi_info:
                if w[0] != wifi[0]:
                    f.write(";".join(w)+"\n")                                                   
    except Exception as e:
        pass

def page_set():
    html = '<html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body>'
    html += '<h1>ftDuino32</h1><h2>Setup done</h2>'
    html += '<p>The ftduino32 will now reboot and use the newly configured WiFi network.</p>'
    html += '</body></html>'

    return html

def page_main():
    # scan for networks to show them i a dropdown
    networks = scan()

    html = '<html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body>'
    html += '<h1>ftDuino32</h1><h2>WiFi Setup</h2>'

    html += '<form action="/set">'

    # build network dropdown  
    html += '<label for="network">Network: </label>'
    html += '<select name="network" id="network">'
    for nw in networks: html += '<option value="'+nw+'">'+nw+'</option>'
    html += '</select><br>'

    html += '<label for="password">Password: </label>'
    html += '<input type="text" id="password" name="password"><br><br>'
    html += '<input type="submit" value="Submit">'

    html += '</form>'

    html += '</body></html>'

    return html

try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('', 80))
    s.listen(5)

    while True:
        conn, addr = s.accept()
        request = conn.recv(1024)
        request = request.decode().split('\n')[0].split()

        reboot = False
        response = None
        if len(request) > 1:
            if request[0].lower() == "get":
                p = request[1].split('?')
                if len(p) > 1 and p[0] == '/set':
                    # extract parameters
                    parms = { }
                    q = p[1].split('&')
                    for i in q:
                        h = i.split('=')
                        if len(h) == 2:
                            parms[h[0]] = h[1]

                    if "network" in parms and "password" in parms:    
                        save( (parms["network"], parms["password"] ) )
                        response = page_set()
                        reboot = True
        
        # load main page by default
        if not response: response = page_main()

        conn.send(response)
        conn.close()

        # reboot if setup was successful
        if reboot:
            time.sleep(2)
            import machine
            machine.reset()

except KeyboardInterrupt:
    print("Shutdown by user")
    s.close()
except Exception as e:
    print("Shutdown:", str(e))
    s.close()
    raise(e)
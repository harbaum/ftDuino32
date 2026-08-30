# simple_web.py
#
# A very simple web server able to serve just one single page. This is still
# sufficient to control the LED and the output O2 via a browser.

# Based on https://RandomNerdTutorials.com

import socket, network, machine
import ftduino32.io.output

led = machine.Pin(2, machine.Pin.OUT)

dev = ftduino32.io.output.Output(False)
dev.status()

# make sure output matches LED state
dev.set_o(dev.O1, 255 if led.value() else 0, dev.HIGH)

def web_page():
    if led.value() == 1:
        gpio_state="ON"
    else:
        gpio_state="OFF"

    html = """
<html>
    <head>
        <title>ftDuino32 Web Server</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link rel="icon" href="data:,">
        <style>html { font-family: Helvetica; display:inline-block; margin: 0px auto; text-align: center; }  
                 h1 { color: #0F3376; padding: 2vh;}
                 p  { font-size: 1.5rem;}
                .button { display: inline-block; background-color: #069602; border: none; border-radius: 4px; color: white; padding: 16px 40px; text-decoration: none; font-size: 30px; margin: 2px; cursor: pointer; }
                .button2 { background-color: #960202; } 
        </style>
    </head>
    <body>
        <h1>ftDuino32 Web Server</h1> 
        <p>State: <strong>""" + gpio_state + """</strong></p>
        <p><a href="/?state=on"><button class="button">ON</button></a></p>
        <p><a href="/?state=off"><button class="button button2">OFF</button></a></p>
    </body>
</html>"""  
    return html

# prepare to accept connections on port 80 from any host
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('', 80))
s.listen(5)

print("Simple web server")
print("http://"+network.WLAN().ifconfig()[0])

try:
    while True:
        conn, addr = s.accept()

        # print('Got a connection from %s' % str(addr))
        request = conn.recv(1024)
        request = request.decode().strip()
        # print('Content = %s' % request)

        try:
            url = request.split("\n")[0].split()[1]

            if url.endswith('?state=on'):
                print('SWITCH ON')
                led.value(1)

            if url.endswith('?state=off'):
                print('SWITCH OFF')
                led.value(0)

            dev.set_o(dev.O1, 255 if led.value() else 0, dev.HIGH)
        except:
            print("decoding failed")

        response = web_page()
        conn.send('HTTP/1.1 200 OK\n')
        conn.send('Content-Type: text/html\n')
        conn.send('Connection: close\n\n')
        conn.sendall(response)
        conn.close()
except KeyboardInterrupt:
    print("Shutdown by user")
    s.close()
except Exception as e:
    print("Shutdown:", str(e))
    s.close()
    raise(e)

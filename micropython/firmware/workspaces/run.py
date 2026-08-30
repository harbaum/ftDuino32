# run.py - run a robopro coding project
import uasyncio as asyncio

async def count():    
    for i in range(5):
        await asyncio.sleep(.2)
        print("I", i)

def patch(code):
    # ---------- patch robo pro coding generated code --------------
    lines = code.splitlines()

    # search for last line that has an import
    last_import = -1
    for i in range(len(lines)):
        if len(lines[i].split()) and ( lines[i].split()[0] == "import" or lines[i].split()[0] == "from"):
            last_import = i

    # skip white lines after last import (just for nicer looks)
    while len(lines[last_import+1].strip()) == 0:
        last_import += 1

    # indent everything after last import
    for i in range(len(lines)):
        if i > last_import:
            lines[i] = "    " + lines[i]    

    # insert async function definition after last import
    lines = lines[:last_import+1] + [ "async def main():" ] + lines[last_import+1:]

    # disable time import and replace all calls to time with async ones
    for i in range(len(lines)):    
        if len(lines[i].split()) == 2 and lines[i].split() == [ "import", "time" ]:
            lines[i] = "# " + lines[i]
        if len(lines[i].split()) and lines[i].split()[0].startswith("time."):
            lines[i] = lines[i].replace("time.", "await asyncio.")   
        if len(lines[i].split()) and lines[i].split()[0].startswith("print"):
            lines[i] += "; await asyncio.sleep(0.001)"   

    return "\n".join(lines)

async def run(code):
    code = patch(code)

    print("------------------------------------------------------------------------------")
    print(code)
    print("------------------------------------------------------------------------------")

    # exec code to load function(s)
    exec(code)

    # run function asynchronously
    print("RUN")
    await main()

async def execute(a):
    await asyncio.gather(count(), run(a), count())

def main(name):
    import os
    os.chdir("/workspaces/"+name)

    with open(name+".py") as f:
        # start with uasyncio
        asyncio.run(execute(f.read()) ) 

# unload any fischertechnik stuff which may be there
# from a previous run
import sys
for m in sys.modules:
    mp = m.split(".")
    if mp[0] == "fischertechnik" or mp[0] == "lib":
        # print("unloading", m)
        del sys.modules[m]

main("test2")
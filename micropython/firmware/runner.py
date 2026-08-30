# runner.py

# Run a python script with the working directory being set to its location
#
# Some python app scripts may depend on other files stored in the same
# directory. Scripts run from the IDE are not run from their directory but
# instead downloaded directly into ram for execution and run with the root
# dir as working directory. 
#
# This runner script runs a python app script from the device file system and
# sets the working directly appropriately.
#
#

import sys, os

# base name of app to be run
# APPBASE = "graphics/gifview"
APPBASE = "internet/picoweb_demo"

# create full path to app to be run
APP = "/apps/"+APPBASE+"/"+APPBASE.split("/")[-1]+".py"

# pythonic dot path and bare appname
path = APP[1:].rsplit(".",1)[0].replace("/", ".")
appname = APP.rsplit("/",1)[1].rsplit(".",1)[0]

# make sure module is not loaded yet
if appname in sys.modules:
    del sys.modules[appname]

# make sure submodules can still be loaded relative to root
if "/" not in sys.path:
    sys.path.append("/")

# set working directory to app own directory or to /apps
try:
    os.chdir(APP.rsplit("/",1)[0])
except:
    os.chdir(APP.rsplit("/",2)[0])

# import app by bare name only
__import__(appname)

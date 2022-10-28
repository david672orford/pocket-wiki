from flask import Flask
import os, sys

app = Flask(__name__, instance_relative_config=True)
default_config = dict(
	APP_DISPLAY_NAME = 'Pocket Wiki',
	SECRET_KEY = None,
	)
app.config.from_mapping(**default_config)
app.config.from_pyfile('config.py')
app.wiki_root = os.path.join(app.instance_path, "wiki")

error_count = 0
for item in default_config.keys():
	if app.config[item] is None:
		sys.stderr.write("ERROR: Required configuration item %s is not defined\n" % item)
		error_count += 1
if error_count > 0:
	sys.exit(1)

from . import views


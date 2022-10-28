from flask import request, render_template, abort, redirect
from glob import glob
from operator import itemgetter

from . import app
from .wiki import Wiki, WikiPage

wiki = Wiki(app.wiki_root)

@app.route('/', methods=['GET','POST'])
def index():
	return page('index')

# A page from the wiki
@app.route('/<path:path>', methods=['GET','POST'])
def page(path):
	try:
		page = wiki.load_page(path)
	except PermissionError:
		abort(403)

	action = request.values.get('action')

	if action == 'save':
		assert request.method == 'POST'
		page.meta['title'] = request.form['title']
		page.content = request.form['content']
		page.save()
		return redirect(request.url)

	if action == 'edit' or page.is_new:
		return render_template("page_edit.html", page=page)

	breadcrumbs = [(app.config['APP_DISPLAY_NAME'], '/')]
	for i in range(len(page.folders)):
		breadcrumbs.append((page.folders[i].capitalize(), "/" + "/".join(page.folders[:i+1]) + "/"))

	page.render()
	return render_template("page_view.html", page = page, action = action, breadcrumbs = breadcrumbs)

# List of all the pages in the wiki
@app.route('/sitemap')
def sitemap():
	pages = []
	for path in glob(app.wiki_root + "/**/*.md", recursive=True):
		href = path[len(app.wiki_root)+1:-3]		# cut off wiki_root and ".md"
		if href.endswith("/index"):
			href = href[:-5]
		page = WikiPage(wiki)
		page.load(href)
		pages.append((page.meta['title'], href))
	pages = sorted(pages, key=itemgetter(1))
	return render_template("sitemap.html", page=DummyPage("Sitemap"), pages=pages)

class DummyPage(object):
	def __init__(self, title):
		self.meta = {'title':title}

@app.route('/favicon.ico')
def favicon():
	abort(404)




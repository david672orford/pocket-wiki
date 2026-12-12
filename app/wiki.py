import os
import yaml
import markdown
from .markdown_mermaid import InlineMermaidExtension
from lxml.html.clean import Cleaner

class Wiki(object):
	def __init__(self, wiki_root):
		self.wiki_root = wiki_root
		self.markdown = markdown.Markdown(extensions=[
			"tables",
			"codehilite",
			"fenced_code",
			"smarty",
			InlineMermaidExtension(),
			])
		self.cleaner = Cleaner(
			allow_tags = (
				"a", "img",
				"h1", "h2", "h3", "h4", "h5", "h6",
				"strong", "em", "b", "i", "sub", "sup",
				"p", "pre", "div", "blockquote",
				"br", "hr",
				"ul", "ol", "li",
				"table", "thead", "tbody", "tr", "th", "td",
				),	
			remove_unknown_tags = False,
			safe_attrs = set(["class", "style", "href", "src", "alt"]),
			)

	# Convert Markdown to HTML
	def renderer(self, text):
		text = text.strip()
		if text == "":
			return ""
		html = self.markdown.convert(text)
		html = self.cleaner.clean_html(html)

		# FIXME: this is a hack
		#assert html.startswith("<div>")
		#assert html.endswith("</div>")
		#html = html[5:-6] + "\n"

		return html

	def load_page(self, path):
		page = WikiPage(self)
		page.load(path)
		return page

class WikiPage(object):
	def __init__(self, wiki):
		self.wiki = wiki
		self.html = None
		self.uses_pygments = None
		self.uses_mermaid = None

	def load(self, path):

		# Take the path from the requested URL and figure out the following:
		# 1) The path of the actual Markdown file
		# 2) The names of the folders to reach it (for use as breadcrumbs)
		# 3) The last component of the path which the user chose (as the initial title)
		split_path = path.split("/")
		if path.endswith("/"):					# "animals/elephants/"
			self.folders = split_path[:-2]
			path += "index.md"
			default_title = split_path[-2]
		else:									# "animals/elephants/habits"
			self.folders = split_path[:-1]
			path += ".md"
			default_title = split_path[-1]

		# Make sure the Markdown file really is in our instance directory
		path = os.path.realpath(os.path.join(self.wiki.wiki_root, path))
		if not path.startswith(self.wiki.wiki_root):
			raise PermissionError()

		self.path = path

		try:
			# Load page from a file
			with open(self.path, 'r', encoding='utf-8') as f:
				text = f.read()
				if text.startswith("---"):				# YAML metadata present
					parts = text.split("---\n",2)
					self.meta = yaml.safe_load(parts[1])
					self.content = parts[2]
				else:									# YAML metadata not present
					self.meta = {}
					self.content = text
			self.is_new = False
		except FileNotFoundError:						# new page
			self.meta = {}
			self.content = ""
			self.is_new = True

		if not "title" in self.meta:
			self.meta["title"] = default_title.capitalize().replace("_"," ").replace("-", " ")

	# Convert the wiki page body from Markdown to an HTML fragment
	def render(self):
		self.html = self.wiki.renderer(self.content)
		self.uses_mermaid = '<div class="mermaid">' in self.html

	# Save self.content to the markdown file
	def save(self):
		if self.is_new:
			folder = os.path.dirname(self.path)
			if not os.path.exists(folder):
				os.makedirs(folder)
		with open(self.path, "w", encoding="utf-8") as f:
			f.write("---\n")
			f.write(yaml.dump(self.meta))
			f.write("---\n")
			f.write(self.content.replace("\r\n","\n"))


# Docs
# * https://github.com/Python-Markdown/markdown
# * https://python-markdown.github.io/extensions/
# * https://python-markdown.github.io/extensions/api/
# Examples
# * https://github.com/stlehmann/markdown-graphviz
# * https://github.com/oruelle/md_mermaid
# 

import re
import markdown

mermaid_start = re.compile(r"^```\s*mermaid\s*$")
mermaid_end = re.compile(r"^```\s*$")

class InlineMermaidExtension(markdown.Extension):
	def extendMarkdown(self, md):
		md.registerExtension(self)
		md.preprocessors.register(InlineMermaidPreprocessor(md), "mermaid_block", 35)

class InlineMermaidPreprocessor(markdown.preprocessors.Preprocessor):
	def run(self, lines):
		mermaid = False
		for line in lines:
			if not mermaid:
				m = mermaid_start.match(line)
				if m:
					mermaid = True
					yield '\n<div class="mermaid">'
					continue
			if mermaid:
				m = mermaid_end.match(line)
				if m:
					mermaid = False
					yield '</div>'
					yield ""		# ensures paragraph break after
					continue
			yield line


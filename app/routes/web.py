from flask import Blueprint,render_template
web=Blueprint("web",__name__)
@web.route("/",defaults={"page":"dashboard"})
@web.route("/<any(analyzer,history,analytics):page>")
def view(page): return render_template(page+".html",page=page)

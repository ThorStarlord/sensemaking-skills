from markupsafe import escape, Markup

print(escape("<example>"), Markup("A&B").replace("&", "and"))

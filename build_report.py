"""Puts the pages onto a saved, closed Power BI file.  Usage: python build_report.py in.pbix out.pbix"""
import hashlib, json, sys, zipfile
from pathlib import Path
HERE = Path(__file__).parent
RED, YEL, INK, CREAM = "#DA291C", "#FFC72C", "#27251F", "#FFF4DC"
S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
txt = lambda s: lit("'" + s.replace("'", "''") + "'")
num = lambda n: lit(f"{n}D")
yes, no = lit("true"), lit("false")
col = lambda c: {"solid": {"color": txt(c)}}
p = lambda **k: [{"properties": k}]
MEAS = {"Review Count", "Average Stars", "Average Stars Exact", "One Star Share", "Unhappy Reviews", "Complaint Share", "Gave One Star", "Quote"}
def field(r):
    e, n = r.split(".", 1)
    return {("Measure" if n in MEAS else "Column"): {"Expression": {"SourceRef": {"Entity": e}}, "Property": n}}
def proj(r, label=None):
    d = {"field": field(r), "queryRef": r, "nativeQueryRef": r.split(".", 1)[1]}
    if label: d["displayName"] = label
    return d
pages = []
def page(name, art):
    pages.append({"id": hashlib.md5(("mcd" + name).encode()).hexdigest()[:20], "name": name, "art": art, "v": []})
def vis(kind, x, y, w, h, alt, objects, roles=None, sort=None, **box):
    P = pages[-1]; i = len(P["v"])
    c = {"general": p(altText=txt(alt)), "title": p(show=no), "subTitle": p(show=no), "background": p(show=no), "border": p(show=no), "dropShadow": p(show=no), "visualHeader": p(show=no),
         "padding": p(left=num(0), right=num(0), top=num(0), bottom=num(0))}
    c.update(box)
    v = {"$schema": S + "visualContainer/2.12.0/schema.json", "name": hashlib.md5(f"{P['id']}{i}".encode()).hexdigest()[:20], "position": {"x": x, "y": y, "z": i * 1000, "height": h, "width": w, "tabOrder": i * 1000},
         "visual": {"visualType": kind, "objects": objects, "visualContainerObjects": c, "drillFilterOtherVisuals": True}}
    if roles:
        v["visual"]["query"] = {"queryState": {k: {"projections": [proj(*(r if isinstance(r, tuple) else (r,))) for r in rs]} for k, rs in roles.items()}}
        if sort: v["visual"]["query"]["sortDefinition"] = {"sort": [{"field": field(sort[0]), "direction": sort[1]}]}
    P["v"].append(v); return v
def words(x, y, w, h, *paras):
    """Each paragraph: (text, size, colour, bold, font, align)"""
    ps = []
    for t, size, c, bold, *rest in paras:
        st = {"fontSize": f"{size}pt", "color": c, "fontFamily": rest[0] if rest else "Segoe UI"}
        if bold: st["fontWeight"] = "bold"
        q = {"textRuns": [{"value": t, "textStyle": st}]}
        if len(rest) > 1: q["horizontalTextAlignment"] = rest[1]
        ps.append(q)
    return vis("textbox", x, y, w, h, " ".join(q[0] for q in paras), {"general": p(paragraphs=ps)})
def only(v, column, value):
    e, n = column.split(".")
    v["filterConfig"] = {"filters": [{"name": v["name"][:12] + "only", "field": field(column), "type": "Categorical", "howCreated": "User",
        "filter": {"Version": 2, "From": [{"Name": "r", "Entity": e, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": n}}], "Values": [[{"Literal": {"Value": "'" + value.replace("'", "''") + "'"}}]]}}}]}}]}
def card(x, y, w, h, alt, measure, size, font, color, wrap=False):
    return vis("card", x, y, w, h, alt, {"labels": p(fontSize=num(size), fontFamily=txt(font), color=col(color), labelDisplayUnits=num(1)), "categoryLabels": p(show=no), "wordWrap": p(show=yes if wrap else no)}, {"Values": [measure]})

# ---------- page 1 ----------
page("What goes wrong", "fries.jpg")
words(60, 428, 660, 84, ("28,729 Google reviews, 36 US restaurants. Each fry is one complaint: its share of the 9,127 written reviews with 1 or 2 stars.", 15, CREAM, False))
words(60, 510, 300, 32, ("Pick a restaurant", 13, YEL, True))
vis("slicer", 60, 544, 400, 62, "Choose a restaurant", {"data": p(mode=txt("Dropdown")), "header": p(show=no), "items": p(fontColor=col(INK), background=col("#FFFFFF"), textSize=num(13))},
    {"Values": ["Restaurants.restaurant"]}, background=p(show=yes, color=col("#FFFFFF"), transparency=num(0)), padding=p(left=num(8), right=num(8), top=num(6), bottom=num(6)))
card(92, 664, 510, 186, "A real customer review for the chosen complaint", "Reviews.Quote", 23, "Segoe Print", INK, True)
vis("clusteredColumnChart", 752, 190, 1126, 590, "Fries chart: share of unhappy reviews that mention each complaint. Slow service 29%, rude or bad service 21%, wrong order 11%, dirty 10%, cold or stale 8%, safety worries 5%, price 2%, something broken 2%.",
    {"dataPoint": p(fill=col(YEL)), "legend": p(show=no), "valueAxis": p(show=no, gridlineShow=no, start=num(0), end=num(0.31)),
     "categoryAxis": p(show=yes, showAxisTitle=no, labelColor=col(INK), fontSize=num(13), bold=yes, fontFamily=txt("Segoe UI"), innerPadding=num(25), maxMarginFactor=lit("30L"), concatenateLabels=no),
     "labels": p(show=yes, color=col("#FFFFFF"), fontSize=num(22), bold=yes, fontFamily=txt("Arial Black"), labelPosition=txt("OutsideEnd"))},
    {"Category": ["Complaint types.complaint"], "Y": ["Reviews.Complaint Share"]}, ("Reviews.Complaint Share", "Descending"))
words(60, 946, 480, 126, ("Source: Google reviews collected by June 2023 (Kaggle). Complaints were found by key words, and 37% of unhappy reviews matched none. A review can have several. Handwritten notes cover all restaurants. Independent project, not connected to or approved by McDonald's.", 9.5, CREAM, False))

# ---------- page 2 ----------
page("Where it goes wrong", "receipt.jpg")
receipt = vis("tableEx", 84, 146, 524, 846, "Receipt listing 36 restaurants with average stars and the share of one star reviews, best to worst",
    {"columnHeaders": p(fontFamily=txt("Consolas"), fontSize=num(13), bold=yes, fontColor=col(INK), backColor=col("#FFFFFF")),
     "values": p(fontFamily=txt("Consolas"), fontSize=num(13), fontColorPrimary=col(INK), fontColorSecondary=col(INK), backColorPrimary=col("#FFFFFF"), backColorSecondary=col("#FFFFFF")),
     "grid": p(rowPadding=num(0), gridHorizontal=no, gridVertical=no, outlineWeight=num(0)), "total": p(totals=no),
     "columnWidth": [{"properties": {"value": num(w)}, "selector": {"metadata": m}} for m, w in (("Restaurants.restaurant", 310), ("Reviews.Average Stars Exact", 90), ("Reviews.One Star Share", 110))]},
    {"Values": [("Restaurants.restaurant", "Restaurant"), ("Reviews.Average Stars Exact", "Stars"), ("Reviews.One Star Share", "One star")]}, ("Reviews.Average Stars Exact", "Descending"))
bags = []
for x, who, name, note in ((726, "8th Avenue, New York", "8th Avenue", "870 reviews"), (1120, "Penn Station, New York", "Penn Station", "1,140 reviews"), (1510, "Inside Macy's, New York", "Inside Macy's", "only 60 reviews")):
    words(x, 326, 270, 44, (name, 19, INK, True, "Segoe UI", "center"))
    b = card(x, 366, 270, 118, f"Average stars, {who}", "Reviews.Average Stars", 66, "Arial Black", INK); only(b, "Restaurants.restaurant", who); bags.append(b)
    words(x, 480, 270, 34, ("stars", 15, INK, True, "Segoe UI", "center"))
    words(x, 548, 270, 34, (note, 13, INK, False, "Segoe UI", "center"))
words(724, 664, 640, 74, ("Ratings have slipped three years in a row", 18, INK, True), ("Average stars, by how old the review was. Zoomed in, so the scale does not start at zero.", 12, INK, False))
trend = vis("lineChart", 712, 742, 664, 238, "Average stars by age of review: 3.08 five years ago, 3.27, 3.33 three years ago, 3.24, 3.15, 3.08 in the past year",
    {"general": p(responsive=no), "dataPoint": [{"properties": {"fill": col(RED)}, "selector": {"metadata": "Reviews.Average Stars Exact"}}], "legend": p(show=no), "lineStyles": p(lineChartType=txt("linear"), strokeWidth=num(5), showMarker=yes, markerSize=num(9)), "valueAxis": p(show=no, gridlineShow=no, start=num(2.95), end=num(3.42)),
     "categoryAxis": p(show=yes, showAxisTitle=no, labelColor=col(INK), fontSize=num(13)), "labels": p(show=yes, color=col(INK), fontSize=num(17), bold=yes, labelPosition=txt("Above"))},
    {"Category": ["Ages.age"], "Y": ["Reviews.Average Stars Exact"]}, ("Ages.age", "Ascending"))
only_ages = {"name": "agesknown", "field": field("Ages.age"), "type": "Categorical", "howCreated": "User", "filter": {"Version": 2, "From": [{"Name": "a", "Entity": "Ages", "Type": 0}], "Where": [{"Condition": {"Not": {"Expression": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "a"}}, "Property": "age"}}], "Values": [[{"Literal": {"Value": "null"}}]]}}}}}]}}
trend["filterConfig"] = {"filters": [only_ages]}
words(1472, 736, 366, 250, ("1. The wait. It is the top complaint.", 16, "#FFFFFF", True), (" ", 6, "#FFFFFF", False), ("2. How staff treat people. It gets the harshest ratings.", 16, "#FFFFFF", True), (" ", 6, "#FFFFFF", False), ("3. Go and see what Penn Station does differently.", 16, "#FFFFFF", True))
words(696, 1014, 1200, 60, ("Source: Google reviews collected by June 2023 (Kaggle). Distances are straight lines on the map. Four restaurants with three reviews each were left out. Independent project, not connected to or approved by McDonald's.", 9, INK, False))
pages[1]["noFilter"] = [(receipt["name"], b["name"]) for b in bags] + [(trend["name"], b["name"]) for b in bags]

# ---------- write the file ----------
theme = {"name": "McDonalds", "dataColors": [YEL, RED, INK, "#D9A864", "#9E1510"], "background": "#FFFFFF", "foreground": INK, "tableAccent": RED,
         "textClasses": {"label": {"color": INK, "fontFace": "Segoe UI", "fontSize": 15}, "title": {"color": INK, "fontFace": "Segoe UI Semibold", "fontSize": 15}},
         "visualStyles": {"slicer": {"*": {"items": [{"fontColor": {"solid": {"color": INK}}, "background": {"solid": {"color": "#FFFFFF"}}, "textSize": 14}]}}}}
src, dst = sys.argv[1:3]
z = zipfile.ZipFile(src); D = "Report/definition/"; R = "Report/StaticResources/RegisteredResources/"
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).encode()
rep = json.loads(z.read(D + "report.json").decode("utf-8-sig"))
rep["themeCollection"]["customTheme"]["name"] = "McD_Theme.json"
for k in rep["resourcePackages"]:
    if k["name"] == "RegisteredResources":
        k["items"] = [{"name": "McD_Theme.json", "path": "McD_Theme.json", "type": "CustomTheme"}] + [{"name": q["art"], "path": q["art"], "type": "Image"} for q in pages]
pj = json.loads(z.read(D + "pages/pages.json").decode("utf-8-sig")); pj.update(pageOrder=[q["id"] for q in pages], activePageName=pages[0]["id"])
with zipfile.ZipFile(dst, "w") as o:
    for i in z.infolist():
        if i.filename.startswith((D + "pages/", R)) or i.filename in ("SecurityBindings", D + "report.json"): continue
        b = z.read(i.filename)
        if i.filename == "[Content_Types].xml":
            b = b.replace(b'<Override PartName="/SecurityBindings" ContentType="" />', b"")
            if b'Extension="jpg"' not in b: b = b.replace(b"<Default ", b'<Default Extension="jpg" ContentType="" /><Default ', 1)
        o.writestr(i.filename, b, compress_type=i.compress_type)
    W = lambda n, b: o.writestr(n, b, compress_type=zipfile.ZIP_DEFLATED)
    W(D + "report.json", dump(rep)); W(D + "pages/pages.json", dump(pj)); W(R + "McD_Theme.json", dump(theme))
    for q in pages:
        W(R + q["art"], (HERE / "art" / q["art"]).read_bytes())
        image = {"name": txt(q["art"]), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": q["art"]}}}, "scaling": txt("Fit")}
        g = {"$schema": S + "page/2.1.0/schema.json", "name": q["id"], "displayName": q["name"], "displayOption": "FitToPage", "height": 1080, "width": 1920,
             "objects": {"background": p(image={"image": image}, transparency=num(0), color=col("#FFFFFF"))}}
        if q.get("noFilter"): g["visualInteractions"] = [{"source": a, "target": b, "type": "NoFilter"} for a, b in q["noFilter"]]
        W(D + f"pages/{q['id']}/page.json", dump(g))
        for v in q["v"]: W(D + f"pages/{q['id']}/visuals/{v['name']}/visual.json", dump(v))
print("built", [(q["name"], len(q["v"])) for q in pages])

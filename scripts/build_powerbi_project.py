"""Generate the SubscribeCo churn dashboard as a Power BI Project (.pbip).

A .pbip project is Power BI's text-based format: the data model is written in
TMDL and the report pages/visuals in PBIR JSON. Power BI Desktop opens it like
a normal report (File > Open > SubscribeCo_Churn_Dashboard.pbip), and you can
then File > Save As a .pbix.

Usage:  python scripts/build_powerbi_project.py
Output: dashboard/SubscribeCo_Churn_Dashboard.pbip
        dashboard/SubscribeCo_Churn_Dashboard.SemanticModel/
        dashboard/SubscribeCo_Churn_Dashboard.Report/
"""
import json
import shutil
import uuid
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dashboard"
NAME = "SubscribeCo_Churn_Dashboard"
SM = OUT / f"{NAME}.SemanticModel"
RP = OUT / f"{NAME}.Report"
DATA_FOLDER = str(ROOT / "data" / "processed") + "\\"

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"
V_VISUAL, V_PAGE, V_REPORT = "2.4.0", "2.0.0", "3.0.0"

ORANGE, BLUE, GREY, AMBER, INK = "#F47230", "#257DE0", "#B8C4D6", "#F2A600", "#191919"


def guid(*parts):
    """Stable GUIDs, so re-running the script doesn't create noisy diffs."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "subscribeco/" + "/".join(parts)))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path, obj):
    write(path, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def q(name):
    """Quote a TMDL object name when it contains spaces or symbols."""
    return name if name.replace("_", "").isalnum() else "'" + name.replace("'", "''") + "'"


# =============================================================================
# 1. SEMANTIC MODEL (TMDL)
# =============================================================================
TYPE_MAP = {"str": ("string", "type text"), "int64": ("int64", "Int64.Type"),
            "float64": ("double", "type number")}

COLUMN_FORMATS = {
    "monthly_charges_inr": "₹#,0", "total_charges_inr": "₹#,0", "expected_monthly_loss_inr": "₹#,0",
    "monthly_charges": "\\$#,0.00", "total_charges": "\\$#,0.00", "churn_probability": "0.0%",
    "coefficient": "0.00", "odds_ratio": "0.00",
}
SORT_BY = {"risk_band": "Risk Order", "tenure_group": "Tenure Order"}

# (name, DAX expression, format string)
MEASURES = {
    "customers_scored": [
        ("Total Customers", "COUNTROWS ( customers_scored )", "#,0"),
        ("Churned Customers", 'CALCULATE ( [Total Customers], customers_scored[churn] = "Yes" )', "#,0"),
        ("Active Customers", 'CALCULATE ( [Total Customers], customers_scored[churn] = "No" )', "#,0"),
        ("Churn Rate", "DIVIDE ( [Churned Customers], [Total Customers] )", "0.0%"),
        ("Company Churn Rate", "CALCULATE ( [Churn Rate], ALL ( customers_scored ) )", "0.0%"),
        ("Churn Rate (Internet)",
         'CALCULATE ( [Churn Rate], customers_scored[internet_service] <> "No" )', "0.0%"),
        ("Monthly Revenue", "SUM ( customers_scored[monthly_charges_inr] )", "₹#,0"),
        ("Monthly Revenue Lost", 'CALCULATE ( [Monthly Revenue], customers_scored[churn] = "Yes" )', "₹#,0"),
        ("Yearly Revenue Lost", "[Monthly Revenue Lost] * 12", "₹#,0"),
        ("% Revenue Lost", "DIVIDE ( [Monthly Revenue Lost], [Monthly Revenue] )", "0.0%"),
        ("Monthly Revenue Lost (L)", "[Monthly Revenue Lost] / 100000", '"₹"#,0.0" L"'),
        ("Monthly Revenue Lost (display)",
         '"₹" & FORMAT ( [Monthly Revenue Lost] / 10000000, "0.00" ) & " Cr"', None),
        ("Yearly Revenue Lost (display)",
         '"₹" & FORMAT ( [Yearly Revenue Lost] / 10000000, "0.00" ) & " Cr a year"', None),
        ("Avg Tenure (months)", "AVERAGE ( customers_scored[tenure_months] )", "0.0"),
        ("Avg Tenure (display)", 'FORMAT ( [Avg Tenure (months)], "0.0" ) & " months"', None),
        ("Avg Tenure - Churned",
         'CALCULATE ( [Avg Tenure (months)], customers_scored[churn] = "Yes" )', "0.0"),
        ("Avg Tenure - Stayed",
         'CALCULATE ( [Avg Tenure (months)], customers_scored[churn] = "No" )', "0.0"),
        ("Avg CLV", "AVERAGE ( customers_scored[total_charges_inr] )", "₹#,0"),
        ("Avg CLV (display)", '"₹" & FORMAT ( [Avg CLV] / 100000, "0.00" ) & " L"', None),
        ("Simple CLV", "AVERAGE ( customers_scored[monthly_charges_inr] ) * [Avg Tenure (months)]", "₹#,0"),
        ("High Risk Active Customers",
         'CALCULATE ( [Total Customers], customers_scored[risk_band] = "High", customers_scored[churn] = "No" )',
         "#,0"),
        ("Medium Risk Active Customers",
         'CALCULATE ( [Total Customers], customers_scored[risk_band] = "Medium", customers_scored[churn] = "No" )',
         "#,0"),
        ("Yearly Revenue at Risk (High)",
         'CALCULATE ( [Monthly Revenue], customers_scored[risk_band] = "High", customers_scored[churn] = "No" ) * 12',
         "₹#,0"),
        ("Yearly Revenue at Risk (display)",
         '"₹" & FORMAT ( [Yearly Revenue at Risk (High)] / 10000000, "0.00" ) & " Cr"', None),
        ("Month-to-Month Revenue Lost",
         'CALCULATE ( [Monthly Revenue Lost], customers_scored[contract] = "Month-to-month" )', "₹#,0"),
        ("What-If Yearly Savings", "[Month-to-Month Revenue Lost] * [Retention % Value] * 12", "₹#,0"),
        ("What-If Savings (display)",
         '"Keep " & FORMAT ( [Retention % Value], "0%" ) & " → save ₹" '
         '& FORMAT ( [What-If Yearly Savings] / 10000000, "0.00" ) & " Cr / year"', None),
        # Colour measures used for conditional formatting (Format > Bars > fx > Field value)
        ("Bar Colour",
         f'IF ( [Churn Rate] > [Company Churn Rate], "{ORANGE}", "{GREY}" )', None),
        ("Risk Colour",
         f'SWITCH ( SELECTEDVALUE ( customers_scored[risk_band] ), "High", "{ORANGE}", '
         f'"Medium", "{AMBER}", "{GREY}" )', None),
    ],
    "churn_drivers": [
        ("Factor Weight (Top 8)",
         "IF ( MAX ( churn_drivers[Importance Rank] ) <= 8, SUM ( churn_drivers[coefficient] ) )", "0.00"),
        ("Odds Ratio", "MAX ( churn_drivers[odds_ratio] )", '0.00"x"'),
        ("Factor Colour", f'IF ( SUM ( churn_drivers[coefficient] ) > 0, "{ORANGE}", "{BLUE}" )', None),
    ],
    "Retention %": [
        ("Retention % Value",
         "IF ( ISFILTERED ( 'Retention %'[Retention %] ), MAX ( 'Retention %'[Retention %] ), 0.2 )", "0%"),
    ],
}

CALC_COLUMNS = {
    "customers_scored": [
        ("Risk Order", 'SWITCH ( customers_scored[risk_band], "High", 1, "Medium", 2, 3 )'),
        ("Tenure Order", 'SWITCH ( customers_scored[tenure_group], "0-6 months", 1, "7-12 months", 2, '
                         '"13-24 months", 3, "25-48 months", 4, 5 )'),
    ],
    "churn_drivers": [
        ("Importance Rank", "RANKX ( ALL ( churn_drivers ), ABS ( churn_drivers[coefficient] ), , DESC, DENSE )"),
    ],
}


def tmdl_measure(table, name, expr, fmt):
    lines = [f"\tmeasure {q(name)} = {expr}"]
    if fmt:
        if '"' in fmt:                       # TMDL: quote the value and double inner quotes
            fmt = '"' + fmt.replace('"', '""') + '"'
        lines.append(f"\t\tformatString: {fmt}")
    lines.append(f"\t\tlineageTag: {guid(table, 'measure', name)}")
    return "\n".join(lines) + "\n"


def tmdl_csv_table(table, csv_file):
    df = pd.read_csv(ROOT / "data" / "processed" / csv_file)
    out = [f"table {q(table)}", f"\tlineageTag: {guid(table)}", ""]
    for name, expr, fmt in MEASURES.get(table, []):
        out.append(tmdl_measure(table, name, expr, fmt))
    for col, dtype in df.dtypes.astype(str).items():
        tm_type = TYPE_MAP[dtype][0]
        block = [f"\tcolumn {q(col)}", f"\t\tdataType: {tm_type}"]
        if col in COLUMN_FORMATS:
            block.append(f"\t\tformatString: {COLUMN_FORMATS[col]}")
        block += [f"\t\tlineageTag: {guid(table, col)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {col}"]
        if col in SORT_BY and table == "customers_scored":
            block.append(f"\t\tsortByColumn: {q(SORT_BY[col])}")
        block += ["", "\t\tannotation SummarizationSetBy = User", ""]
        out.append("\n".join(block))
    for name, expr in CALC_COLUMNS.get(table, []):
        out.append("\n".join([f"\tcolumn {q(name)} = {expr}", "\t\tdataType: int64", "\t\tformatString: 0",
                              f"\t\tlineageTag: {guid(table, name)}", "\t\tsummarizeBy: none", "",
                              "\t\tannotation SummarizationSetBy = User", ""]))
    # Power Query (M): read the CSV from the DataFolder parameter and set column types
    types = ", ".join(f'{{"{c}", {TYPE_MAP[t][1]}}}' for c, t in df.dtypes.astype(str).items())
    m = [
        "let",
        f'    Source = Csv.Document(File.Contents(DataFolder & "{csv_file}"), '
        f'[Delimiter = ",", Columns = {len(df.columns)}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),',
        f'    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{{types}}}, "en-US")',
        "in",
        '    #"Changed Type"',
    ]
    out.append(f"\tpartition {q(table)} = m\n\t\tmode: import\n\t\tsource =\n"
               + "\n".join("\t\t\t\t" + l for l in m) + "\n")
    out.append("\tannotation PBI_ResultType = Table\n")
    return "\n".join(out)


def tmdl_retention_table():
    t = "Retention %"
    out = [f"table {q(t)}", f"\tlineageTag: {guid(t)}", ""]
    for name, expr, fmt in MEASURES[t]:
        out.append(tmdl_measure(t, name, expr, fmt))
    out.append("\n".join([
        "\tcolumn 'Retention %'", "\t\tdataType: double", "\t\tisDataTypeInferred", "\t\tformatString: 0%", f"\t\tlineageTag: {guid(t, 'col')}",
        "\t\tsummarizeBy: none", "\t\tisNameInferred", "\t\tsourceColumn: [Retention %]", "",
        "\t\tannotation SummarizationSetBy = User", ""]))
    out.append("\tpartition 'Retention %' = calculated\n\t\tmode: import\n\t\tsource = "
               'SELECTCOLUMNS ( GENERATESERIES ( 0, 50, 5 ), "Retention %", [Value] / 100 )\n')
    out.append("\tannotation PBI_Id = " + guid(t, "id").replace("-", "") + "\n")
    return "\n".join(out)


def build_semantic_model():
    write_json(SM / "definition.pbism", {
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {}})
    write_json(SM / ".platform", {
        "$schema": f"{SCHEMA}/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NAME},
        "config": {"version": "2.0", "logicalId": guid("sm-logical")}})
    write(SM / "definition" / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
    tables = ["customers_scored", "action_list", "churn_drivers", "Retention %"]
    write(SM / "definition" / "model.tmdl", "\n".join([
        "model Model",
        "\tculture: en-US",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-US",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        'annotation PBI_QueryOrder = ["DataFolder","customers_scored","action_list","churn_drivers"]',
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        *[f"ref table {q(t)}" for t in tables],
        ""]))
    # The folder holding the CSVs. Change it in Power BI: Transform data > Edit parameters.
    write(SM / "definition" / "expressions.tmdl",
          f'expression DataFolder = "{DATA_FOLDER}" meta [IsParameterQuery=true, Type="Text", '
          f'IsParameterQueryRequired=true]\n\tlineageTag: {guid("DataFolder")}\n\n'
          "\tannotation PBI_ResultType = Text\n")
    tdir = SM / "definition" / "tables"
    write(tdir / "customers_scored.tmdl", tmdl_csv_table("customers_scored", "customers_scored.csv"))
    write(tdir / "action_list.tmdl", tmdl_csv_table("action_list", "action_list_high_risk.csv"))
    write(tdir / "churn_drivers.tmdl", tmdl_csv_table("churn_drivers", "churn_drivers.csv"))
    write(tdir / "Retention %.tmdl", tmdl_retention_table())


# =============================================================================
# 2. REPORT (PBIR)
# =============================================================================
def lit(v):
    """A literal value as Power BI stores it."""
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, (int, float)):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(hex_):
    return {"solid": {"color": lit(hex_)}}


def field(table, prop, kind="Measure"):
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def proj(table, prop, kind="Measure", display=None):
    p = {"field": field(table, prop, kind), "queryRef": f"{table}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    return p


def measure_color(table, measure):
    return {"solid": {"color": {"expr": field(table, measure)}}}


def container(title=None, bg=None, show_title=True):
    o = {}
    if title:
        o["title"] = [{"properties": {"show": lit(show_title), "text": lit(title),
                                      "fontSize": lit(12), "bold": lit(True), "fontColor": color(INK)}}]
    if bg:
        o["background"] = [{"properties": {"show": lit(True), "color": color(bg), "transparency": lit(0)}}]
        o["border"] = [{"properties": {"show": lit(False)}}]
    return o


class Page:
    def __init__(self, name, display):
        self.name, self.display, self.visuals, self.z = name, display, [], 1000

    def add(self, vname, x, y, w, h, visual):
        self.visuals.append({
            "$schema": f"{SCHEMA}/item/report/definition/visualContainer/{V_VISUAL}/schema.json",
            "name": vname,
            "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
            "visual": visual})
        self.z += 100

    # ---- visual builders -------------------------------------------------
    def header(self, title, subtitle):
        runs = [{"value": "SubscribeCo  |  " + title,
                 "textStyle": {"fontWeight": "bold", "fontSize": "20pt", "color": "#FFFFFF"}},
                {"value": "      " + subtitle, "textStyle": {"fontSize": "11pt", "color": "#C9CED6"}}]
        self.add("header", 0, 0, 1280, 56, {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": runs}]}}]},
            "visualContainerObjects": container(bg=INK)})

    def text(self, vname, x, y, w, h, bold_line, normal_line, accent=ORANGE):
        paras = [{"textRuns": [{"value": bold_line,
                                "textStyle": {"fontWeight": "bold", "fontSize": "14pt", "color": INK}}]},
                 {"textRuns": [{"value": normal_line, "textStyle": {"fontSize": "11pt", "color": "#666666"}}]}]
        self.add(vname, x, y, w, h, {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": paras}}]},
            "visualContainerObjects": container(bg="#FFFFFF")})
        self.add(vname + "Accent", x, y, 6, h, {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": " "}]}]}}]},
            "visualContainerObjects": container(bg=accent)})

    def card(self, vname, x, y, w, h, measure, label, value_color=INK, table="customers_scored"):
        self.add(vname, x, y, w, h, {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [proj(table, measure, display=label)]}}},
            "objects": {
                "labels": [{"properties": {"fontSize": lit(26), "color": color(value_color),
                                           "labelDisplayUnits": lit(1)}}],
                "categoryLabels": [{"properties": {"show": lit(True), "fontSize": lit(10),
                                                   "color": color("#666666")}}]},
            "visualContainerObjects": container()})

    def bar(self, vname, x, y, w, h, title, category, value, *, vtype="clusteredBarChart",
            cat_table="customers_scored", val_table="customers_scored", colour_measure="Bar Colour",
            series=None, tooltips=None, sort_desc=False, categorical_axis=False):
        qs = {"Category": {"projections": [proj(cat_table, category, "Column")]},
              "Y": {"projections": [proj(val_table, value)]}}
        if series:
            qs["Series"] = {"projections": [proj(cat_table, series, "Column")]}
        if tooltips:
            qs["Tooltips"] = {"projections": [proj(val_table, t) for t in tooltips]}
        query = {"queryState": qs}
        if sort_desc:
            query["sortDefinition"] = {"sort": [{"field": field(val_table, value), "direction": "Descending"}],
                                       "isDefaultSort": False}
        objects = {"labels": [{"properties": {"show": lit(True), "fontSize": lit(10)}}],
                   "valueAxis": [{"properties": {"show": lit(False), "gridlineShow": lit(False)}}],
                   "categoryAxis": [{"properties": {"fontSize": lit(10)}}]}
        if categorical_axis:
            objects["categoryAxis"][0]["properties"]["axisType"] = lit("Categorical")
        if series:
            objects["legend"] = [{"properties": {"show": lit(True), "position": lit("Top")}}]
            objects["dataPoint"] = [
                {"properties": {"fill": color(ORANGE)}, "selector": {"data": [{"scopeId": {"Comparison": {
                    "ComparisonKind": 0, "Left": field(cat_table, series, "Column"),
                    "Right": {"Literal": {"Value": "'No'"}}}}}]}},
                {"properties": {"fill": color(BLUE)}, "selector": {"data": [{"scopeId": {"Comparison": {
                    "ComparisonKind": 0, "Left": field(cat_table, series, "Column"),
                    "Right": {"Literal": {"Value": "'Yes'"}}}}}]}}]
        elif colour_measure:
            objects["dataPoint"] = [{"properties": {"fill": measure_color(val_table, colour_measure)},
                                     "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
        self.add(vname, x, y, w, h, {"visualType": vtype, "query": query, "objects": objects,
                                     "visualContainerObjects": container(title)})

    def line(self, vname, x, y, w, h, title, category, value):
        self.add(vname, x, y, w, h, {
            "visualType": "lineChart",
            "query": {"queryState": {"Category": {"projections": [proj("customers_scored", category, "Column")]},
                                     "Y": {"projections": [proj("customers_scored", value)]}}},
            "objects": {"labels": [{"properties": {"show": lit(True), "fontSize": lit(10)}}],
                        "lineStyles": [{"properties": {"strokeWidth": lit(3), "showMarker": lit(True)}}],
                        "dataPoint": [{"properties": {"fill": color(ORANGE)}}],
                        "valueAxis": [{"properties": {"gridlineShow": lit(False)}}]},
            "visualContainerObjects": container(title)})

    def slicer(self, vname, x, y, w, h, column, title, table="customers_scored", mode="Dropdown"):
        self.add(vname, x, y, w, h, {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [proj(table, column, "Column")]}}},
            "objects": {"data": [{"properties": {"mode": lit(mode)}}],
                        "header": [{"properties": {"show": lit(True), "text": lit(title)}}]},
            "visualContainerObjects": container()})

    def table(self, vname, x, y, w, h, title, table, columns, sort_col):
        self.add(vname, x, y, w, h, {
            "visualType": "tableEx",
            "query": {"queryState": {"Values": {"projections": [
                proj(table, c, "Column", display=d) for c, d in columns]}},
                "sortDefinition": {"sort": [{"field": field(table, sort_col, "Column"),
                                             "direction": "Descending"}], "isDefaultSort": False}},
            "objects": {"columnHeaders": [{"properties": {"fontSize": lit(10), "bold": lit(True)}}],
                        "values": [{"properties": {"fontSize": lit(10)}}]},
            "visualContainerObjects": container(title)})


def build_pages():
    M = 16                      # margin
    pages = []

    # ---------------- Page 1: Executive Summary ----------------
    p = Page("p1ExecutiveSummary", "Executive Summary")
    p.header("Executive Summary", "How big is our churn problem?")
    cw = (1280 - 5 * M) / 4
    cards = [("kpiChurn", "Churn Rate", "Churn rate · 1,869 of 7,043 left", ORANGE),
             ("kpiLost", "Monthly Revenue Lost (display)", "Monthly revenue lost · ₹14.19 Cr a year", ORANGE),
             ("kpiTenure", "Avg Tenure (display)", "Average tenure · leavers 18 vs stayers 38 months", INK),
             ("kpiClv", "Avg CLV (display)", "Avg customer lifetime value", INK)]
    for i, (n, m, label, col) in enumerate(cards):
        p.card(n, M + i * (cw + M), 72, cw, 110, m, label, col)
    p.text("headline", M, 198, 1280 - 2 * M, 66,
           "We lost 1,869 customers (26.5%) last month, taking ₹1.18 Cr of monthly revenue (₹14.2 Cr a year).",
           "Month-to-month customers in their first year are the biggest risk. One segment "
           "(month-to-month + electronic check) causes 56% of all lost revenue.")
    w3 = (1280 - 4 * M) / 3
    p.bar("contractChurn", M, 280, w3, 424, "Month-to-month customers churn 15x more than two-year",
          "contract", "Churn Rate", sort_desc=True)
    p.line("tenureChurn", M * 2 + w3, 280, w3, 424, "More than half of new customers leave within 6 months",
           "tenure_group", "Churn Rate")
    p.bar("contractLoss", M * 3 + w3 * 2, 280, w3, 424, "Month-to-month causes 87% of lost revenue (₹ lakh/month)",
          "contract", "Monthly Revenue Lost (L)", sort_desc=True)
    pages.append(p)

    # ---------------- Page 2: Why They Leave ----------------
    p = Page("p2WhyTheyLeave", "Why They Leave")
    p.header("Why They Leave", "Drivers of churn & customer personas")
    for i, (col, t) in enumerate([("contract", "Contract"), ("internet_service", "Internet service"),
                                  ("payment_method", "Payment method"), ("senior_citizen", "Senior citizen"),
                                  ("persona", "Persona")]):
        p.slicer(f"slicer{i}", M + i * (230 + M), 66, 230, 62, col, t)
    p.bar("paymentChurn", M, 140, w3, 280, "Electronic-check payers churn 3x more than auto-pay",
          "payment_method", "Churn Rate", sort_desc=True)
    p.bar("techSupport", M * 2 + w3, 140, w3, 280, "Tech support halves fiber churn (orange = no support)",
          "internet_service", "Churn Rate (Internet)", vtype="clusteredColumnChart", series="tech_support")
    p.bar("addons", M * 3 + w3 * 2, 140, w3, 280, "Every extra add-on makes customers stickier",
          "num_addon_services", "Churn Rate (Internet)", vtype="clusteredColumnChart", categorical_axis=True)
    w2 = (1280 - 3 * M) / 2
    p.bar("personas", M, 432, w2, 272, "'New & Nervous' churn most and cause 49% of lost revenue",
          "persona", "Churn Rate", tooltips=["Monthly Revenue Lost", "Total Customers"], sort_desc=True)
    p.bar("drivers", M * 2 + w2, 432, w2, 272, "Top churn factors (orange raises risk, blue lowers it)",
          "factor", "Factor Weight (Top 8)", cat_table="churn_drivers", val_table="churn_drivers",
          colour_measure="Factor Colour", tooltips=["Odds Ratio"], sort_desc=True)
    pages.append(p)

    # ---------------- Page 3: Action List ----------------
    p = Page("p3ActionList", "Action List")
    p.header("Action List", "Active customers to contact this week")
    p.card("kpiHigh", M, 72, cw, 110, "High Risk Active Customers", "High-risk active customers · call personally", ORANGE)
    p.card("kpiMedium", M * 2 + cw, 72, cw, 110, "Medium Risk Active Customers", "Medium-risk active customers · email offer", AMBER)
    p.card("kpiAtRisk", M * 3 + cw * 2, 72, cw, 110, "Yearly Revenue at Risk (display)", "Yearly revenue at risk (High band)", INK)
    p.slicer("whatIfSlider", M * 4 + cw * 3, 72, cw, 52, "Retention %", "What-if: % of month-to-month leavers kept",
             table="Retention %", mode="Single")
    p.card("whatIfSavings", M * 4 + cw * 3, 128, cw, 54, "What-If Savings (display)", "Yearly savings", BLUE)
    p.bar("riskBands", M, 198, 300, 506, "Active customers by risk band", "risk_band", "Active Customers",
          colour_measure="Risk Colour")
    p.table("actionTable", M * 2 + 300, 198, 1280 - 3 * M - 300, 506,
            "High-risk customers to call, sorted by expected monthly loss", "action_list",
            [("customer_id", "Customer"), ("persona", "Persona"), ("contract", "Contract"),
             ("tenure_months", "Tenure (mo)"), ("payment_method", "Payment"),
             ("internet_service", "Internet"), ("monthly_charges_inr", "Bill ₹"),
             ("churn_probability", "Churn risk"), ("expected_monthly_loss_inr", "Expected loss ₹/mo"),
             ("main_risk_reason", "Main reason")],
            "expected_monthly_loss_inr")
    pages.append(p)
    return pages


def build_report():
    write_json(RP / "definition.pbir", {
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
    write_json(RP / ".platform", {
        "$schema": f"{SCHEMA}/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NAME},
        "config": {"version": "2.0", "logicalId": guid("report-logical")}})
    d = RP / "definition"
    write_json(d / "version.json", {
        "$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    theme_name = "SubscribeCo_Theme.json"
    write_json(d / "report.json", {
        "$schema": f"{SCHEMA}/item/report/definition/report/{V_REPORT}/schema.json",
        "themeCollection": {"customTheme": {
            "name": theme_name,
            "reportVersionAtImport": {"visual": V_VISUAL, "page": V_PAGE, "report": V_REPORT},
            "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": theme_name, "path": theme_name, "type": "CustomTheme"}]}]})
    res = RP / "StaticResources" / "RegisteredResources"
    res.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUT / "subscribeco_theme.json", res / theme_name)

    pages = build_pages()
    write_json(d / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p.name for p in pages], "activePageName": pages[0].name})
    for p in pages:
        write_json(d / "pages" / p.name / "page.json", {
            "$schema": f"{SCHEMA}/item/report/definition/page/{V_PAGE}/schema.json",
            "name": p.name, "displayName": p.display, "displayOption": "FitToPage",
            "height": 720, "width": 1280})
        for v in p.visuals:
            write_json(d / "pages" / p.name / "visuals" / v["name"] / "visual.json", v)
    return pages


def main():
    for folder in (SM, RP):
        if folder.exists():
            shutil.rmtree(folder)
    build_semantic_model()
    pages = build_report()
    write_json(OUT / f"{NAME}.pbip", {
        "$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True}})
    write(OUT / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
    n = sum(len(p.visuals) for p in pages)
    print(f"Built {NAME}.pbip: {len(pages)} pages, {n} visuals, "
          f"{sum(len(v) for v in MEASURES.values())} measures")


if __name__ == "__main__":
    main()

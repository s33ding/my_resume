import html
import json
from collections import defaultdict

import pandas as pd

from portfolio import academic, layout
from portfolio.paths import DATA_DIR

SITE_URL = "https://roberto.levav.it/accomplishments.html"


def load_data(file_path):
    df = pd.read_csv(file_path)
    cols = ["name", "hours", "link", "plataform", "date", "type"]
    if "expires" in df.columns:
        cols.append("expires")
    if "hashtag" in df.columns:
        cols.append("hashtag")
    df = df[cols]
    if "hashtag" not in df.columns:
        df["hashtag"] = ""
    if "expires" not in df.columns:
        df["expires"] = ""
    df["expires"] = df["expires"].fillna("")
    df["hashtag"] = df["hashtag"].fillna("")
    df["date"] = df["date"].fillna("")
    df["hours"] = df["hours"].fillna("")
    df["year"] = pd.to_datetime(df["date"], errors="coerce").dt.year
    df = df.sort_values(by="date", ascending=False, na_position="last")
    return df


def generate_year_options(df):
    years = pd.to_numeric(df["year"], errors="coerce").dropna().astype(int).unique()
    return "\n".join(
        f"<option value='{year}'>{year}</option>"
        for year in sorted(years, reverse=True)
    )


def generate_platform_options(df):
    platforms = df["plataform"].dropna().astype(str).str.strip().unique()
    return "\n".join(f"<option value='{p}'>{p}</option>" for p in sorted(platforms))


def generate_type_options(df):
    types = df["type"].dropna().astype(str).unique()
    return "\n".join(f"<option value='{t}'>{t}</option>" for t in sorted(types))


def _hours_text(hours):
    h = str(hours).strip()
    if not h or h.lower() == "nan":
        return '<span class="muted">—</span>'
    return f"{h}"


def generate_table_rows(df):
    rows = []
    for _, row in df.iterrows():
        year = "" if pd.isna(row["year"]) else int(row["year"])
        platform = str(row["plataform"]).strip()
        expires = (
            ""
            if pd.isna(row.get("expires", ""))
            else str(row.get("expires", "")).strip()
        )
        if expires.lower() == "nan":
            expires = ""
        link = str(row["link"]).strip()
        has_link = link and link.lower() != "nan"
        action = (
            f'<a href="{link}" target="_blank" rel="noopener">View</a>'
            if has_link
            else '<span class="muted">—</span>'
        )
        rows.append(f"""
        <tr data-year="{year}" data-date="{row["date"]}" data-hours="{row["hours"]}" data-platform="{platform}" data-type="{row["type"]}" data-expires="{expires}">
            <td data-label="Course">{row["name"]}</td>
            <td data-label="Hours">{_hours_text(row["hours"])}</td>
            <td data-label="Platform">{platform}</td>
            <td data-label="Type">{row["type"]}</td>
            <td data-label="Date">{row["date"]}</td>
            <td data-label="Certificate">{action}</td>
        </tr>""")
    return "\n".join(rows)


def generate_html(df):
    return f"""{
        layout.head(
            "Roberto Diniz — Accomplishments",
            "Courses and certifications earned by Roberto Moreira Diniz.",
            SITE_URL,
        )
    }{layout.navbar("en", "courses", switch=False)}<main class="page">
    <div class="wrap">
        <header class="page-head">
            <p class="section__label">Courses &amp; certifications</p>
            <h1>Accomplishments</h1>
            <p>Every entry links to its certificate. Roberto Moreira Diniz.</p>
            <div class="section__divider"></div>
        </header>

        <div class="stats">
            <div><strong id="totalCourses">0</strong> Entries</div>
            <div><strong id="totalHours">0</strong> Total Hours</div>
            <div><strong id="totalPlatforms">0</strong> Platforms</div>
        </div>

        <div class="controls">
            <input type="text" id="search" onkeyup="filterData()" placeholder="Search for courses...">
            <select id="yearFilter" onchange="filterData()">
                <option value="">All Years</option>
                {generate_year_options(df)}
            </select>
            <select id="platformFilter" onchange="filterData()">
                <option value="">All Platforms</option>
                {generate_platform_options(df)}
            </select>
            <select id="typeFilter" onchange="filterData()">
                <option value="">All Types</option>
                {generate_type_options(df)}
            </select>
        </div>

        <table id="data-table">
            <thead>
                <tr>
                    <th onclick="sortTable(0, 'str')">Course</th>
                    <th onclick="sortTable(1, 'num')">Hours</th>
                    <th onclick="sortTable(2, 'str')">Platform</th>
                    <th onclick="sortTable(3, 'str')">Type</th>
                    <th onclick="sortTable(4, 'str')">Date</th>
                    <th>Certificate</th>
                </tr>
            </thead>
            <tbody>
                {generate_table_rows(df)}
            </tbody>
        </table>
        <div class="empty" id="emptyState">No results match your filters.</div>

        <footer class="page-foot">
            Published at <a href="{SITE_URL}">roberto.levav.it/accomplishments.html</a>
        </footer>
    </div>
</main>
{layout.footer("en")}
{layout.THEME_SCRIPT}

    <script>
        var table = document.getElementById("data-table");

        function updateStatistics() {{
            var tr = table.tBodies[0].getElementsByTagName("tr");
            var totalCourses = 0, totalHours = 0;
            var platforms = {{}};
            for (var i = 0; i < tr.length; i++) {{
                if (tr[i].style.display !== "none") {{
                    totalCourses++;
                    totalHours += parseFloat(tr[i].getAttribute("data-hours")) || 0;
                    var p = (tr[i].getAttribute("data-platform") || "").trim();
                    if (p) platforms[p] = true;
                }}
            }}
            document.getElementById("totalCourses").innerText = totalCourses;
            document.getElementById("totalHours").innerText = totalHours.toFixed(1);
            document.getElementById("totalPlatforms").innerText = Object.keys(platforms).length;
            document.getElementById("emptyState").style.display = totalCourses === 0 ? "block" : "none";
        }}

        function filterData() {{
            var search = document.getElementById("search").value.toLowerCase();
            var yearFilter = document.getElementById("yearFilter").value;
            var platformFilter = document.getElementById("platformFilter").value.toLowerCase();
            var typeFilter = document.getElementById("typeFilter").value.toLowerCase();
            var tr = table.tBodies[0].getElementsByTagName("tr");

            for (var i = 0; i < tr.length; i++) {{
                var name = tr[i].cells[0].textContent || "";
                var rowYear = tr[i].getAttribute("data-year");
                var rowPlatform = (tr[i].getAttribute("data-platform") || "").toLowerCase();
                var rowType = (tr[i].getAttribute("data-type") || "").toLowerCase();

                var match = name.toLowerCase().indexOf(search) > -1 &&
                    (yearFilter === "" || rowYear === yearFilter) &&
                    (platformFilter === "" || rowPlatform === platformFilter) &&
                    (typeFilter === "" || rowType === typeFilter);
                tr[i].style.display = match ? "" : "none";
            }}
            updateStatistics();
        }}

        function sortTable(n, type) {{
            var rows = Array.from(table.tBodies[0].rows);
            var ascending = table.getAttribute("data-sort-col") != n || table.getAttribute("data-sort-dir") !== "asc";
            table.setAttribute("data-sort-col", n);
            table.setAttribute("data-sort-dir", ascending ? "asc" : "desc");
            rows.sort(function(a, b) {{
                var x = a.cells[n].innerText.trim(), y = b.cells[n].innerText.trim();
                if (type === "num") {{ return ascending ? (parseFloat(x)||0) - (parseFloat(y)||0) : (parseFloat(y)||0) - (parseFloat(x)||0); }}
                return ascending ? x.localeCompare(y) : y.localeCompare(x);
            }});
            rows.forEach(function(r) {{ table.tBodies[0].appendChild(r); }});
        }}

        window.onload = updateStatistics;
    </script>
</body>
</html>
"""


def save_html(output_file, content):
    with open(output_file, "w", encoding="utf-8") as file:
        file.write(content)
    print(f"Dashboard generated: {output_file}")


def accomplishments_html(data, output_file):
    df = load_data(data)
    html_content = generate_html(df)
    save_html(output_file=output_file, content=html_content)


DASH_URL = "https://roberto.levav.it/dash.html"


def _transcript_series_js(transcript):
    """Build JS literals for the IESB transcript.

    Returns (labels_json, approved_json, monthly_json) where:
      - labels/approved: approved subjects per semester period (chronological)
      - monthly_json: {"YYYY-MM": count} expanding each semester across its
        active months so it can be cross-plotted on a monthly time axis.
        Counts completed (Aprovado/Dispensado) + in-progress (Matriculado)
        subjects, excluding Reprovado / canceled ones.
    """
    if not transcript:
        return "[]", "[]", "{}"

    # Situations that count on the monthly chart: completed or in progress.
    counted_situations = {"Aprovado", "Dispensado", "Matriculado"}

    appr = defaultdict(int)
    per_period_all = defaultdict(int)
    for s in transcript:
        if s.get("situacao") in ("Aprovado", "Dispensado"):
            appr[s["period"]] += 1
        if s.get("situacao") in counted_situations:
            per_period_all[s["period"]] += 1

    def _key(p):
        sem, yr = p.split("/")
        return (int(yr), int(sem))

    labels = sorted(appr, key=_key)
    data = [appr[p] for p in labels]

    # Expand each period into its active months (approx IESB calendar):
    # semester 1 -> Feb..Jun, semester 2 -> Aug..Dec. Special periods (e.g. 10)
    # map to a single month (their own number clamped to 1..12).
    monthly = defaultdict(int)
    for period, cnt in per_period_all.items():
        sem, yr = period.split("/")
        sem, yr = int(sem), int(yr)
        if sem == 1:
            months = range(2, 7)
        elif sem == 2:
            months = range(8, 13)
        else:
            months = [min(max(sem, 1), 12)]
        for mo in months:
            monthly[f"{yr:04d}-{mo:02d}"] += cnt
    return json.dumps(labels), json.dumps(data), json.dumps(dict(monthly))


def _analysis_html():
    """Static "What the data shows" block (reviewed LLM output).

    Reads data/activity_analysis.json; returns "" when the file is missing.
    """
    path = DATA_DIR / "activity_analysis.json"
    if not path.exists():
        return ""
    with path.open(encoding="utf-8") as handle:
        a = json.load(handle)

    def li(items):
        return "".join(f"<li>{html.escape(x)}</li>" for x in items)

    return f"""<div class="analysis">
                <h3>What the data shows</h3>
                <p class="analysis-head">{html.escape(a.get("headline", ""))}</p>
                <ul>{li(a.get("findings", []))}</ul>
                <p class="analysis-sub">Limits</p>
                <ul class="analysis-caveats">{li(a.get("caveats", []))}</ul>
                <p class="analysis-meta">Written by {html.escape(a.get("model", ""))}, data through {html.escape(a.get("data_through", ""))}. {html.escape(a.get("reviewed", ""))}</p>
            </div>"""


def generate_dash_html(
    df,
    transcript=None,
    pdi_monthly=None,
    gh_private_monthly=None,
    goals_api_url="",
    priority_goals=(),
):
    priority_json = json.dumps(list(priority_goals))
    gh_private_json = json.dumps(gh_private_monthly or {})
    goals_api_json = json.dumps(goals_api_url or "")
    acad_labels, acad_data, acad_monthly = _transcript_series_js(transcript)
    pdi_monthly_json = json.dumps(pdi_monthly or {})
    chart_scripts = (
        '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>\n'
        '<script src="https://cdn.jsdelivr.net/npm/chartjs-adapter-date-fns@3.0.0/'
        'dist/chartjs-adapter-date-fns.bundle.min.js"></script>'
    )
    return f"""{
        layout.head(
            "Roberto Diniz — Dashboard",
            "Learning and activity dashboard of Roberto Moreira Diniz.",
            DASH_URL,
            extra=chart_scripts,
        )
    }{layout.navbar("en", "dashboard", switch=False)}<main class="page">
    <div class="wrap">
        <header class="page-head">
            <p class="section__label">Courses &amp; certifications</p>
            <h1>Dashboard</h1>
            <p>Hours, activity and next goals. Roberto Moreira Diniz.</p>
            <div class="section__divider"></div>
        </header>

        <div class="stats">
            <div><strong id="totalCourses">0</strong> Entries</div>
            <div><strong id="totalHours">0</strong> Total Hours</div>
            <div><strong id="totalPlatforms">0</strong> Platforms</div>
        </div>

        {academic.dashboard_html()}

        <section class="gh" id="comboSection" style="display:none;">
            <h2>Activity Correlation — GitHub vs IESB vs Courses</h2>
            <div class="gh-chart">
                <h3>Monthly: GitHub contributions (public + private) · IESB subjects (approved + in progress) · courses completed</h3>
                <div class="chart-box" style="height:300px;"><canvas id="chartCombo"></canvas></div>
            </div>
            {_analysis_html()}
        </section>

        <section class="growth">
            <div class="growth-card">
                <div class="lbl">This year vs last year</div>
                <div class="pct flat" id="yoyPct">—</div>
                <div class="sub" id="yoySub">entries</div>
            </div>
            <div class="growth-card">
                <div class="lbl">This month vs last month</div>
                <div class="pct flat" id="momPct">—</div>
                <div class="sub" id="momSub">entries</div>
            </div>
            <div class="growth-card">
                <div class="lbl">Active Certifications</div>
                <div class="pct flat" id="certTotal">0</div>
                <div class="sub" id="certSub">professional certs</div>
            </div>
            <div class="growth-card">
                <div class="lbl">Average per year</div>
                <div class="pct flat" id="avgYear">0</div>
                <div class="sub" id="avgSub">entries / active year</div>
            </div>
        </section>

        <section class="cert-expiry" id="certExpirySection">
            <h2>Certifications and expiry</h2>
            <p class="section-note">Filter by status and see when each one expires. Soonest first.</p>
            <div class="cert-tools">
                <label for="certFilter">Show</label>
                <select id="certFilter" onchange="renderCerts()">
                    <option value="all">All certifications</option>
                    <option value="soon">Expiring within 12 months</option>
                    <option value="ok">Valid for more than 12 months</option>
                    <option value="expired">Expired</option>
                    <option value="none">No expiry</option>
                </select>
                <span class="report-hint" id="certCount"></span>
            </div>
            <table class="cert-table" id="certExpiryTable">
                <thead>
                    <tr><th>Certification</th><th>Valid until</th><th>Status</th></tr>
                </thead>
                <tbody id="certExpiryBody"></tbody>
            </table>
        </section>

        <section class="goals" id="goalsSection" style="display:none;">
            <h2>Next goals</h2>
            <p>Courses I am taking next, with the latest progress logged. Priorities first.</p>
            <div class="spotlight" id="goalsSpotlight"></div>
            <table class="cert-table">
                <thead>
                    <tr><th>Goal</th><th>Progress</th><th>Updated</th></tr>
                </thead>
                <tbody id="goalsBody"></tbody>
            </table>
            <div class="chart-card" style="margin-top:16px;">
                <h3>Progress over time (%)</h3>
                <div class="chart-box"><canvas id="chartGoals"></canvas></div>
            </div>
        </section>

        <section class="charts">
            <div class="chart-card">
                <h3>Cumulative Entries Over Time</h3>
                <div class="chart-box"><canvas id="chartCumulative"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>Entries per Month</h3>
                <div class="chart-box"><canvas id="chartMonthly"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>Courses vs Certifications per Year</h3>
                <div class="chart-box"><canvas id="chartCertYear"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>Certifications per Year</h3>
                <div class="chart-box"><canvas id="chartCertOnly"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>Entries per Year</h3>
                <div class="chart-box"><canvas id="chartYear"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>Hours per Year</h3>
                <div class="chart-box"><canvas id="chartHours"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>By Platform</h3>
                <div class="chart-box"><canvas id="chartPlatform"></canvas></div>
            </div>
            <div class="chart-card">
                <h3>By Type</h3>
                <div class="chart-box"><canvas id="chartType"></canvas></div>
            </div>
        </section>

        <div class="report-bar">
            <button type="button" class="dl-btn" onclick="downloadReport()">⬇ Download report (CSV)</button>
            <span class="report-hint" id="reportHint"></span>
        </div>

        <!-- Data source of the charts and of the CSV report. The visible list is accomplishments.html. -->
        <table id="data-table" hidden aria-hidden="true">
            <thead>
                <tr>
                    <th>Course</th>
                    <th>Hours</th>
                    <th>Platform</th>
                    <th>Type</th>
                    <th>Date</th>
                    <th>Certificate</th>
                </tr>
            </thead>
            <tbody>
                {generate_table_rows(df)}
            </tbody>
        </table>

        <p class="all-courses"><a class="btn btn--ghost" href="accomplishments.html">All {
        len(df)
    } courses and certificates &rarr;</a></p>

        <footer class="page-foot">
            Published at <a href="{DASH_URL}">roberto.levav.it/dash.html</a>
        </footer>
    </div>
</main>
{layout.footer("en")}
{layout.THEME_SCRIPT}

    <script>
        var table = document.getElementById("data-table");
        var PALETTE = ["#2563eb","#8b7cff","#4ade80","#f59e0b","#ef4444","#06b6d4","#ec4899","#14b8a6","#a855f7","#f97316","#64748b"];
        var charts = {{}};
        var TC = {{}};
        var CERTS = [];
        var CERT_LABELS = {{ ok: "Valid", soon: "Expiring soon", expired: "Expired", none: "No expiry" }};
        function certStatus(exp) {{
            if (!exp) return "none";
            var now = new Date();
            if (exp <= now) return "expired";
            var limit = new Date(now.getFullYear(), now.getMonth() + 12, now.getDate());
            return exp <= limit ? "soon" : "ok";
        }}
        function renderCerts() {{
            var body = document.getElementById("certExpiryBody");
            if (!body) return;
            var filter = document.getElementById("certFilter").value;
            var shown = CERTS.filter(function(c){{ return filter === "all" || c.status === filter; }});
            body.innerHTML = "";
            shown.forEach(function(c){{
                var tr = document.createElement("tr");
                var tdName = document.createElement("td");
                tdName.setAttribute("data-label", "Certification");
                tdName.textContent = c.name;
                var tdDate = document.createElement("td");
                tdDate.setAttribute("data-label", "Valid until");
                tdDate.className = "exp";
                tdDate.textContent = c.expStr || "no expiry";
                var tdStatus = document.createElement("td");
                tdStatus.setAttribute("data-label", "Status");
                var badge = document.createElement("span");
                badge.className = "status status--" + c.status;
                badge.textContent = CERT_LABELS[c.status] + (c.exp && c.status !== "expired" ? " · " + c.remaining.replace("expiry in ", "") : "");
                tdStatus.appendChild(badge);
                tr.appendChild(tdName); tr.appendChild(tdDate); tr.appendChild(tdStatus);
                body.appendChild(tr);
            }});
            document.getElementById("certCount").textContent = shown.length + " of " + CERTS.length;
            document.getElementById("certExpirySection").style.display = CERTS.length ? "" : "none";
        }}

        function visibleRows() {{
            return Array.from(table.tBodies[0].getElementsByTagName("tr")).filter(function(r) {{ return r.style.display !== "none"; }});
        }}

        function aggregate(rows) {{
            var perYear = {{}}, hoursYear = {{}}, byPlatform = {{}}, byType = {{}};
            var perMonth = {{}}, certYear = {{}}, courseYear = {{}};
            rows.forEach(function(r) {{
                var y = r.getAttribute("data-year") || "—";
                var h = parseFloat(r.getAttribute("data-hours")) || 0;
                var p = (r.getAttribute("data-platform") || "").trim() || "—";
                var t = (r.getAttribute("data-type") || "").trim() || "—";
                var date = (r.getAttribute("data-date") || "").trim();
                perYear[y] = (perYear[y] || 0) + 1;
                hoursYear[y] = (hoursYear[y] || 0) + h;
                byPlatform[p] = (byPlatform[p] || 0) + 1;
                byType[t] = (byType[t] || 0) + 1;
                if (/^\\d{{4}}-\\d{{2}}/.test(date)) {{
                    var ym = date.substring(0, 7);
                    perMonth[ym] = (perMonth[ym] || 0) + 1;
                }}
                var isCert = t.toLowerCase().indexOf("certification") > -1;
                if (isCert) certYear[y] = (certYear[y] || 0) + 1;
                else courseYear[y] = (courseYear[y] || 0) + 1;
            }});
            return {{ perYear: perYear, hoursYear: hoursYear, byPlatform: byPlatform, byType: byType,
                     perMonth: perMonth, certYear: certYear, courseYear: courseYear }};
        }}

        function pctChange(curr, prev) {{
            if (prev === 0) return curr > 0 ? 100 : 0;
            return ((curr - prev) / prev) * 100;
        }}

        function renderPct(el, pct, hasPrev) {{
            var node = document.getElementById(el);
            if (!hasPrev) {{ node.className = "pct flat"; node.innerText = "—"; return; }}
            var cls = pct > 0 ? "up" : (pct < 0 ? "down" : "flat");
            var arrow = pct > 0 ? "▲" : (pct < 0 ? "▼" : "•");
            node.className = "pct " + cls;
            node.innerText = arrow + " " + Math.abs(pct).toFixed(0) + "%";
        }}

        function sortedKeys(obj, numeric) {{
            var keys = Object.keys(obj);
            if (numeric) keys.sort(function(a, b) {{ return (parseInt(a)||0) - (parseInt(b)||0); }});
            else keys.sort(function(a, b) {{ return obj[b] - obj[a]; }});
            return keys;
        }}

        function buildCharts() {{
            var a = aggregate(visibleRows());

            // --- Growth cards ---
            // YoY = year-to-date vs the SAME period last year, using TODAY's date
            // as the cutoff (not the last month with data). This measures the real
            // gap: how far behind the current year is through today's month.
            var today = new Date();
            var cy = today.getFullYear();          // current calendar year (today)
            var py = cy - 1;                        // previous year
            var cutMonth = today.getMonth() + 1;    // 1-12, today's month = YTD cutoff
            var currYtd = 0, prevYtd = 0;
            Object.keys(a.perMonth).forEach(function(ym) {{
                var yr = parseInt(ym.substring(0, 4)), mo = parseInt(ym.substring(5, 7));
                if (yr === cy && mo <= cutMonth) currYtd += a.perMonth[ym];
                if (yr === py && mo <= cutMonth) prevYtd += a.perMonth[ym];
            }});
            var fullPrev = a.perYear[String(py)] || 0;
            renderPct("yoyPct", pctChange(currYtd, prevYtd), true);
            var monthName = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][cutMonth] || "";
            document.getElementById("yoySub").innerText =
                currYtd + " entries by " + monthName + " " + cy + " vs " + prevYtd + " by " + monthName + " " + py + " (same period)";

            // This month vs last month (real calendar months, based on today)
            function ymOffset(base, delta) {{
                var y = base.getFullYear(), m = base.getMonth() + delta;
                y += Math.floor(m / 12); m = ((m % 12) + 12) % 12;
                return y + "-" + (m + 1 < 10 ? "0" + (m + 1) : (m + 1));
            }}
            var thisMonth = ymOffset(today, 0);
            var lastMonth = ymOffset(today, -1);
            var curMo = a.perMonth[thisMonth] || 0;
            var prevMo = a.perMonth[lastMonth] || 0;
            var MN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
            var curLbl = MN[parseInt(thisMonth.substring(5, 7)) - 1] + " " + thisMonth.substring(0, 4);
            var prevLbl = MN[parseInt(lastMonth.substring(5, 7)) - 1] + " " + lastMonth.substring(0, 4);
            renderPct("momPct", pctChange(curMo, prevMo), true);
            document.getElementById("momSub").innerText =
                curMo + " entries this month (" + curLbl + ") vs " + prevMo + " last month (" + prevLbl + ")";

            // Active Certifications: count professional certifications and how many
            // are still valid (no expiry date, or expiry date in the future).
            // Computed from the data-expires / data-type attributes on each row.
            var certRows = Array.prototype.slice.call(table.tBodies[0].rows).filter(function(r){{
                return (r.getAttribute("data-type") || "").toLowerCase().indexOf("certification") > -1;
            }});
            var now = new Date();
            function fmtRemaining(expStr){{
                // Returns "x mth y days" until expiry, or "expired" / "no expiry".
                if (!expStr || expStr.toLowerCase() === "nan") return "no expiry";
                var exp = new Date(expStr + "T00:00:00");
                if (isNaN(exp.getTime())) return "no expiry";
                if (exp <= now) return "expired";
                var months = (exp.getFullYear() - now.getFullYear()) * 12 + (exp.getMonth() - now.getMonth());
                var anchor = new Date(now.getFullYear(), now.getMonth() + months, now.getDate());
                if (anchor > exp) {{ months--; anchor = new Date(now.getFullYear(), now.getMonth() + months, now.getDate()); }}
                var days = Math.round((exp - anchor) / 86400000);
                return "expiry in " + months + " mth " + days + " days";
            }}
            function isActive(expStr){{
                if (!expStr || expStr.toLowerCase() === "nan") return true;
                var exp = new Date(expStr + "T00:00:00");
                if (isNaN(exp.getTime())) return true;
                return exp > now;
            }}
            var certCount = certRows.length;
            var activeCount = certRows.filter(function(r){{ return isActive(r.getAttribute("data-expires")); }}).length;
            document.getElementById("certTotal").className = "pct flat";
            document.getElementById("certTotal").innerText = activeCount + "/" + certCount;
            document.getElementById("certSub").innerText =
                certCount ? activeCount + " of " + certCount + " active" : "no professional certifications";

            // Certification list: status, date and filter (see renderCerts)
            CERTS = certRows.map(function(r){{
                var expStr = (r.getAttribute("data-expires") || "").trim();
                if (expStr.toLowerCase() === "nan") expStr = "";
                var exp = expStr ? new Date(expStr + "T00:00:00") : null;
                if (exp && isNaN(exp.getTime())) exp = null;
                return {{ name: (r.cells[0].textContent || "").trim(), expStr: expStr, exp: exp,
                         status: certStatus(exp), remaining: fmtRemaining(expStr) }};
            }});
            CERTS.sort(function(x, y){{
                if (!x.exp && !y.exp) return x.name.localeCompare(y.name);
                if (!x.exp) return 1;
                if (!y.exp) return -1;
                return x.exp - y.exp;
            }});
            renderCerts();

            var activeYears = Object.keys(a.perYear).filter(function(k){{ return k !== "—"; }}).length;
            var totalEntries = visibleRows().length;
            var avg = activeYears ? (totalEntries / activeYears) : 0;
            document.getElementById("avgYear").className = "pct flat";
            document.getElementById("avgYear").innerText = avg.toFixed(1);
            document.getElementById("avgSub").innerText = totalEntries + " entries over " + activeYears + " years";

            // --- Continuous month axis from first entry until TODAY (fills gaps) ---
            var presentMonths = sortedKeys(a.perMonth, true);
            function fullMonthAxis(firstYm) {{
                if (!firstYm) return [];
                var axis = [];
                var y = parseInt(firstYm.substring(0, 4)), m = parseInt(firstYm.substring(5, 7));
                var now = new Date();
                var endY = now.getFullYear(), endM = now.getMonth() + 1;
                while (y < endY || (y === endY && m <= endM)) {{
                    axis.push(y + "-" + (m < 10 ? "0" + m : m));
                    m++; if (m > 12) {{ m = 1; y++; }}
                }}
                return axis;
            }}
            var mKeys = fullMonthAxis(presentMonths[0]);

            // --- Line: cumulative entries over time (até hoje) ---
            var cum = 0;
            var cumData = mKeys.map(function(k){{ cum += (a.perMonth[k] || 0); return cum; }});
            charts.cumulative = new Chart(document.getElementById("chartCumulative"), {{
                type: "line",
                data: {{ labels: mKeys, datasets: [{{ label: "Cumulative", data: cumData, borderColor: TC.blue, backgroundColor: TC.blueFill, fill: true, tension: 0.25, pointRadius: 0 }}] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true, ticks: {{ precision: 0 }} }}, x: {{ ticks: {{ maxTicksLimit: 10 }} }} }} }}
            }});

            // --- Line: entries per month (até hoje, com linha de média) ---
            var monthVals = mKeys.map(function(k){{ return a.perMonth[k] || 0; }});
            var monthAvg = monthVals.length ? (monthVals.reduce(function(s, v){{ return s + v; }}, 0) / monthVals.length) : 0;
            charts.monthly = new Chart(document.getElementById("chartMonthly"), {{
                type: "line",
                data: {{ labels: mKeys, datasets: [
                    {{ label: "Entries", data: monthVals, borderColor: TC.violet, backgroundColor: TC.violetFill, fill: true, tension: 0.25, pointRadius: 0, order: 2 }},
                    {{ label: "Avg (" + monthAvg.toFixed(1) + "/mo)", data: mKeys.map(function(){{ return monthAvg; }}), borderColor: TC.amber, borderDash: [6, 4], borderWidth: 2, pointRadius: 0, fill: false, tension: 0, order: 1 }}
                ] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: true, position: "top", labels: {{ boxWidth: 12, font: {{ size: 10 }} }} }} }}, scales: {{ y: {{ beginAtZero: true, ticks: {{ precision: 0 }} }}, x: {{ ticks: {{ maxTicksLimit: 10 }} }} }} }}
            }});

            // --- Stacked bar: courses vs certifications per year ---
            var cyKeys = sortedKeys(a.perYear, true).filter(function(k){{ return k !== "—"; }});
            charts.certYear = new Chart(document.getElementById("chartCertYear"), {{
                type: "bar",
                data: {{ labels: cyKeys, datasets: [
                    {{ label: "Courses", data: cyKeys.map(function(k){{return a.courseYear[k]||0;}}), backgroundColor: TC.blue, borderRadius: 4 }},
                    {{ label: "Certifications", data: cyKeys.map(function(k){{return a.certYear[k]||0;}}), backgroundColor: TC.amber, borderRadius: 4 }}
                ] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: "top", labels: {{ boxWidth: 12, font: {{ size: 11 }} }} }} }}, scales: {{ x: {{ stacked: true }}, y: {{ stacked: true, beginAtZero: true, ticks: {{ precision: 0 }} }} }} }}
            }});

            // --- Bar: certifications per year (dedicated) ---
            var certKeys = sortedKeys(a.certYear, true).filter(function(k){{ return k !== "—"; }});
            charts.certOnly = new Chart(document.getElementById("chartCertOnly"), {{
                type: "bar",
                data: {{ labels: certKeys, datasets: [{{ label: "Certifications", data: certKeys.map(function(k){{return a.certYear[k]||0;}}), backgroundColor: TC.amber, borderRadius: 4 }}] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true, ticks: {{ precision: 0, stepSize: 1 }} }} }} }}
            }});

            var yKeys = sortedKeys(a.perYear, true);
            charts.year = new Chart(document.getElementById("chartYear"), {{
                type: "bar",
                data: {{ labels: yKeys, datasets: [{{ label: "Entries", data: yKeys.map(function(k){{return a.perYear[k];}}), backgroundColor: TC.blue, borderRadius: 4 }}] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true, ticks: {{ precision: 0 }} }} }} }}
            }});

            var hKeys = sortedKeys(a.hoursYear, true);
            charts.hours = new Chart(document.getElementById("chartHours"), {{
                type: "bar",
                data: {{ labels: hKeys, datasets: [{{ label: "Hours", data: hKeys.map(function(k){{return Math.round(a.hoursYear[k]*10)/10;}}), backgroundColor: TC.green, borderRadius: 4 }}] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
            }});

            var pKeys = sortedKeys(a.byPlatform, false);
            charts.platform = new Chart(document.getElementById("chartPlatform"), {{
                type: "doughnut",
                data: {{ labels: pKeys, datasets: [{{ data: pKeys.map(function(k){{return a.byPlatform[k];}}), backgroundColor: pKeys.map(function(_, i){{return PALETTE[i % PALETTE.length];}}) }}] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: "right", labels: {{ boxWidth: 12, font: {{ size: 10 }} }} }} }} }}
            }});

            var tKeys = sortedKeys(a.byType, false);
            charts.type = new Chart(document.getElementById("chartType"), {{
                type: "doughnut",
                data: {{ labels: tKeys, datasets: [{{ data: tKeys.map(function(k){{return a.byType[k];}}), backgroundColor: tKeys.map(function(_, i){{return PALETTE[i % PALETTE.length];}}) }}] }},
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: "right", labels: {{ boxWidth: 12, font: {{ size: 11 }} }} }} }} }}
            }});
            buildGoalsChart();
        }}

        // Next goals are fetched at runtime from the backend API (GET /goals),
        // which reads the ProgressTracker table shared with s3-progress-logger.
        var GOALS_API_URL = {goals_api_json};
        var PRIORITY_GOALS = {priority_json};
        var GOALS_DATASETS = [];
        // x is a Chart.js time axis fitted to the earliest and latest logged
        // timestamp (same idea as s3-progress-logger's Plotly graphs).
        var GOALS_XMIN = null, GOALS_XMAX = null;
        // Accepts "YYYY-MM-DD" or "YYYY-MM-DDTHH:MM:SS" (local time, as logged).
        function toDate(d) {{ d = String(d).slice(0, 19); return new Date(d.length === 10 ? d + "T00:00:00" : d); }}
        function goalsSeries(goals) {{
            var all = [];
            goals.forEach(function(g) {{ (g.history || []).forEach(function(h) {{ var t = toDate(h[0]); if (!isNaN(t)) all.push(t); }}); }});
            if (!all.length) {{ GOALS_DATASETS = []; return; }}
            GOALS_XMIN = new Date(Math.min.apply(null, all));
            GOALS_XMAX = new Date(Math.max.apply(null, all));
            GOALS_DATASETS = goals.map(function(g) {{
                var pts = (g.history || [])
                    .map(function(h) {{ return {{ x: toDate(h[0]), y: h[1] }}; }})
                    .filter(function(p) {{ return !isNaN(p.x); }})
                    .sort(function(a, b) {{ return a.x - b.x; }});
                return {{ label: g.name, raw: pts }};
            }});
        }}
        function isPriority(g) {{ return PRIORITY_GOALS.indexOf(g.name) > -1; }}
        function renderSpotlight(goals) {{
            var box = document.getElementById("goalsSpotlight");
            if (!box) return;
            box.innerHTML = "";
            PRIORITY_GOALS.forEach(function(name) {{
                var g = goals.filter(function(x) {{ return x.name === name; }})[0];
                if (!g) return;
                var pct = Math.max(0, Math.min(100, parseInt(g.progress, 10) || 0));
                var card = document.createElement("div");
                card.className = "spot";
                var title = document.createElement("p");
                title.className = "spot__name";
                title.textContent = g.name;
                var num = document.createElement("p");
                num.className = "spot__pct";
                num.textContent = pct + "%";
                var bar = document.createElement("div");
                bar.className = "goal-bar spot__bar" + (pct >= 100 ? " done" : "");
                bar.innerHTML = '<span style="width:' + pct + '%"></span>';
                var upd = document.createElement("p");
                upd.className = "spot__upd";
                upd.textContent = "Updated " + (g.updated || "");
                card.appendChild(title); card.appendChild(num); card.appendChild(bar); card.appendChild(upd);
                box.appendChild(card);
            }});
        }}
        function renderGoals(goals) {{
            var body = document.getElementById("goalsBody");
            body.innerHTML = "";
            renderSpotlight(goals);
            goals = goals.slice().sort(function(a, b) {{
                var ia = PRIORITY_GOALS.indexOf(a.name), ib = PRIORITY_GOALS.indexOf(b.name);
                if (ia < 0) ia = 999;
                if (ib < 0) ib = 999;
                return ia - ib;
            }});
            goals.forEach(function(g) {{
                var pct = Math.max(0, Math.min(100, parseInt(g.progress, 10) || 0));
                var tr = document.createElement("tr");
                if (isPriority(g)) tr.className = "goal-priority";
                var tdName = document.createElement("td");
                tdName.setAttribute("data-label", "Goal");
                if (/^https?:[/][/]/.test(g.link || "")) {{
                    var a = document.createElement("a");
                    a.href = g.link; a.target = "_blank"; a.rel = "noopener"; a.textContent = g.name;
                    tdName.appendChild(a);
                }} else {{
                    tdName.textContent = g.name;
                }}
                var tdPct = document.createElement("td");
                tdPct.setAttribute("data-label", "Progress");
                var done = pct >= 100;
                tdPct.innerHTML = '<div class="goal-bar' + (done ? ' done' : '') + '" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pct +
                    '"><span style="width:' + pct + '%"></span></div><span class="goal-pct' + (done ? ' done' : '') + '">' + (done ? '&#10003; Completed' : pct + '%') + '</span>';
                var tdUpd = document.createElement("td");
                tdUpd.setAttribute("data-label", "Updated");
                tdUpd.className = "exp";
                tdUpd.textContent = g.updated || "";
                tr.appendChild(tdName); tr.appendChild(tdPct); tr.appendChild(tdUpd);
                body.appendChild(tr);
            }});
        }}
        function loadGoals() {{
            if (!GOALS_API_URL) return;
            fetch(GOALS_API_URL)
                .then(function(r) {{ if (!r.ok) throw new Error("goals " + r.status); return r.json(); }})
                .then(function(d) {{
                    var goals = (d && d.items) || [];
                    if (!goals.length) return;
                    renderGoals(goals);
                    goalsSeries(goals);
                    document.getElementById("goalsSection").style.display = "";
                    buildGoalsChart();
                }})
                .catch(function(e) {{ console.warn("Could not load goals:", e); }});
        }}
        // x range from the datasets currently shown (legend clicks hide/show
        // courses), so the axis always fits the visible data.
        function goalsXRange(chart) {{
            var lo = Infinity, hi = -Infinity;
            GOALS_DATASETS.forEach(function(ds, i) {{
                if (chart && !chart.isDatasetVisible(i)) return;
                ds.raw.forEach(function(p) {{ var t = p.x.getTime(); if (t < lo) lo = t; if (t > hi) hi = t; }});
            }});
            if (lo === Infinity) {{ lo = GOALS_XMIN.getTime(); hi = GOALS_XMAX.getTime(); }}
            var last = hi;
            // A single timestamp would give a zero-width range; pad by an hour each side.
            if (lo === hi) {{ lo -= 3600000; hi += 3600000; }}
            return {{ min: lo, max: hi, last: last }};
        }}
        // Each line holds its latest value up to the newest visible timestamp.
        function goalsPoints(ds, last) {{
            var pts = ds.raw.slice();
            if (pts.length && pts[pts.length - 1].x.getTime() < last) pts.push({{ x: new Date(last), y: pts[pts.length - 1].y }});
            return pts;
        }}
        function buildGoalsChart() {{
            var el = document.getElementById("chartGoals");
            if (!el || !GOALS_DATASETS.length) return;
            if (charts.goals) charts.goals.destroy();
            var xr = goalsXRange(null);
            charts.goals = new Chart(el, {{
                type: "line",
                data: {{ datasets: GOALS_DATASETS.map(function(ds, i) {{
                    var c = PALETTE[i % PALETTE.length];
                    return {{ label: ds.label, data: goalsPoints(ds, xr.last), borderColor: c, backgroundColor: c,
                             borderWidth: 2, tension: 0.2, spanGaps: true,
                             pointRadius: ds.raw.length === 1 ? 5 : 3, pointHoverRadius: 6 }};
                }}) }},
                options: {{ responsive: true, maintainAspectRatio: false,
                    interaction: {{ mode: "nearest", axis: "x", intersect: false }},
                    plugins: {{ legend: {{ position: "top", labels: {{ boxWidth: 12, font: {{ size: 11 }} }},
                                         onClick: function(e, item, legend) {{
                                             var ch = legend.chart;
                                             ch.setDatasetVisibility(item.datasetIndex, !ch.isDatasetVisible(item.datasetIndex));
                                             var r = goalsXRange(ch);
                                             ch.options.scales.x.min = r.min; ch.options.scales.x.max = r.max;
                                             ch.data.datasets.forEach(function(d, k) {{ d.data = goalsPoints(GOALS_DATASETS[k], r.last); }});
                                             ch.update();
                                         }} }},
                               tooltip: {{ callbacks: {{ label: function(c) {{ return c.dataset.label + ": " + c.parsed.y + "%"; }} }} }} }},
                    scales: {{ x: {{ type: "time", min: xr.min, max: xr.max, time: {{ tooltipFormat: "yyyy-MM-dd HH:mm", displayFormats: {{ minute: "HH:mm", hour: "MMM d HH:mm", day: "yyyy-MM-dd", week: "yyyy-MM-dd", month: "yyyy-MM" }} }}, ticks: {{ maxTicksLimit: 8 }} }},
                             y: {{ min: 0, max: 100, ticks: {{ stepSize: 25, callback: function(v) {{ return v + "%"; }} }} }} }} }}
            }});
        }}

        function refreshCharts() {{
            Object.keys(charts).forEach(function(k) {{ if (charts[k]) charts[k].destroy(); }});
            buildCharts();
        }}

        function updateStatistics() {{
            var rows = visibleRows();
            var totalHours = 0, platforms = {{}};
            rows.forEach(function(r) {{
                totalHours += parseFloat(r.getAttribute("data-hours")) || 0;
                var p = (r.getAttribute("data-platform") || "").trim();
                if (p) platforms[p] = true;
            }});
            document.getElementById("totalCourses").innerText = rows.length;
            document.getElementById("totalHours").innerText = totalHours.toFixed(1);
            document.getElementById("totalPlatforms").innerText = Object.keys(platforms).length;
            var hint = document.getElementById("reportHint");
            if (hint) hint.innerText = rows.length + " entries";
        }}

        function csvCell(v) {{
            v = (v == null ? "" : String(v));
            return /[",\\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
        }}

        function downloadReport() {{
            var rows = visibleRows();
            var header = ["Course", "Hours", "Platform", "Type", "Date", "Certificate"];
            var lines = [header.map(csvCell).join(",")];
            rows.forEach(function(r) {{
                var cells = r.getElementsByTagName("td");
                var course = (cells[0] && cells[0].textContent || "").trim();
                var hours = (r.getAttribute("data-hours") || "").trim();
                var platform = (r.getAttribute("data-platform") || "").trim();
                var type = (r.getAttribute("data-type") || "").trim();
                var date = (r.getAttribute("data-date") || "").trim();
                var link = "";
                var a = cells[5] && cells[5].getElementsByTagName("a")[0];
                if (a) link = a.getAttribute("href") || "";
                lines.push([course, hours, platform, type, date, link].map(csvCell).join(","));
            }});
            var blob = new Blob(["\\ufeff" + lines.join("\\n")], {{ type: "text/csv;charset=utf-8;" }});
            var url = URL.createObjectURL(blob);
            var stamp = new Date().toISOString().substring(0, 10);
            var a2 = document.createElement("a");
            a2.href = url;
            a2.download = "accomplishments-report-" + stamp + ".csv";
            document.body.appendChild(a2);
            a2.click();
            document.body.removeChild(a2);
            URL.revokeObjectURL(url);
        }}

        function sortTable(n, type) {{
            var rows = Array.from(table.tBodies[0].rows);
            var ascending = table.getAttribute("data-sort-col") != n || table.getAttribute("data-sort-dir") !== "asc";
            table.setAttribute("data-sort-col", n);
            table.setAttribute("data-sort-dir", ascending ? "asc" : "desc");
            rows.sort(function(a, b) {{
                var x = a.cells[n].innerText.trim(), y = b.cells[n].innerText.trim();
                if (type === "num") {{ return ascending ? (parseFloat(x)||0) - (parseFloat(y)||0) : (parseFloat(y)||0) - (parseFloat(x)||0); }}
                return ascending ? x.localeCompare(y) : y.localeCompare(x);
            }});
            rows.forEach(function(r) {{ table.tBodies[0].appendChild(r); }});
        }}

        // Theme-aware defaults for Chart.js (grid lines + ticks follow theme)
        function applyChartTheme() {{
            if (!window.Chart) return;
            var dark = document.documentElement.getAttribute("data-theme") !== "light";
            Chart.defaults.color = dark ? "#8c909f" : "#5b6275";
            Chart.defaults.borderColor = dark ? "rgba(255,255,255,0.07)" : "rgba(0,0,0,0.08)";
            Chart.defaults.plugins.tooltip.backgroundColor = dark ? "#1c1c1f" : "rgba(14,20,37,0.92)";
            Chart.defaults.plugins.tooltip.borderColor = dark ? "#424754" : "rgba(0,0,0,0)";
            Chart.defaults.plugins.tooltip.borderWidth = dark ? 1 : 0;
            Chart.defaults.plugins.tooltip.titleColor = "#dce1fb";
            Chart.defaults.plugins.tooltip.bodyColor = "#dce1fb";
            TC = dark
                ? {{ blue: "#4d8eff", blueFill: "rgba(77,142,255,0.16)", violet: "#818cf8", violetFill: "rgba(129,140,248,0.16)", amber: "#f2b84b", green: "#4ade80" }}
                : {{ blue: "#2563eb", blueFill: "rgba(37,99,235,0.12)", violet: "#8b7cff", violetFill: "rgba(139,124,255,0.12)", amber: "#f59e0b", green: "#4ade80" }};
            PALETTE = dark
                ? ["#4d8eff","#818cf8","#4ade80","#f2b84b","#ff7b72","#38bdf8","#f778ba","#2dd4bf","#c297ff","#ffa657","#8c909f"]
                : ["#2563eb","#8b7cff","#4ade80","#f59e0b","#ef4444","#06b6d4","#ec4899","#14b8a6","#a855f7","#f97316","#64748b"];
        }}
        applyChartTheme();

        function fmt(n) {{ return (n || 0).toLocaleString("en-US"); }}

        function loadGitHub() {{
            // Monthly contribution counts are refreshed every 14 days by the
            // s33ding-github-contributions-sync Lambda into github-contributions.json
            // (same bucket as this page). If that file is missing, fall back to the
            // public API. Only monthly counts are used, no profile data.
            fetch("github-contributions.json")
                .then(function(r) {{ if (!r.ok) throw new Error("no snapshot"); return r.json(); }})
                .then(function(d) {{ buildCombo((d && d.monthly) || {{}}); }})
                .catch(loadGitHubLive);
        }}

        function loadGitHubLive() {{
            var startYear = 2021;                       // first year of data in the dash
            var endYear = new Date().getFullYear();
            var years = [];
            for (var y = startYear; y <= endYear; y++) years.push("y=" + y);
            var url = "https://github-contributions-api.jogruber.de/v4/s33ding?" + years.join("&");

            fetch(url)
                .then(function(r) {{ return r.ok ? r.json() : null; }})
                .then(function(d) {{
                    var perMonth = {{}};
                    if (d && d.contributions) {{
                        d.contributions.forEach(function(day) {{
                            if (day.count > 0) {{
                                var ym = day.date.substring(0, 7);
                                perMonth[ym] = (perMonth[ym] || 0) + day.count;
                            }}
                        }});
                    }}
                    buildCombo(perMonth);
                }})
                .catch(function() {{ buildCombo({{}}); }});
        }}

        // Cross-plot GitHub contributions × IESB subjects (approved + in
        // progress) × courses completed from the base, all on a shared monthly
        // time axis.
        var ACAD_MONTHLY = {acad_monthly};
        var PDI_MONTHLY = {pdi_monthly_json};
        // Private GitHub contributions per month, collected at build time with an
        // authenticated token (portfolio/github_private.py). Counts only.
        var GH_PRIVATE_MONTHLY = {gh_private_json};

        function coursesPerMonth() {{
            // completed courses from the accomplishments table (all rows, not filtered)
            var res = {{}};
            Array.from(table.tBodies[0].getElementsByTagName("tr")).forEach(function(r) {{
                var date = (r.getAttribute("data-date") || "").trim();
                if (/^\\d{{4}}-\\d{{2}}/.test(date)) {{
                    var ym = date.substring(0, 7);
                    res[ym] = (res[ym] || 0) + 1;
                }}
            }});
            return res;
        }}

        function buildCombo(ghMonthly) {{
            var courses = coursesPerMonth();
            // union of all months across the sources
            var monthsSet = {{}};
            [ghMonthly, GH_PRIVATE_MONTHLY, ACAD_MONTHLY, courses, PDI_MONTHLY].forEach(function(obj) {{
                Object.keys(obj).forEach(function(k) {{ monthsSet[k] = true; }});
            }});
            var months = Object.keys(monthsSet).sort();
            if (!months.length) return;

            document.getElementById("comboSection").style.display = "";
            // The public calendar already includes private contributions (profile
            // setting "Include private contributions" is on), so public = calendar - private.
            var ghPriv = months.map(function(m) {{ return GH_PRIVATE_MONTHLY[m] || 0; }});
            var gh = months.map(function(m, i) {{ return Math.max(0, (ghMonthly[m] || 0) - ghPriv[i]); }});
            var darkTheme = document.documentElement.getAttribute("data-theme") !== "light";
            var privColor = darkTheme ? "#a371f7" : "#6f42c1";
            var iesb = months.map(function(m) {{ return ACAD_MONTHLY[m] || 0; }});
            var crs = months.map(function(m) {{ return courses[m] || 0; }});
            var pdi = months.map(function(m) {{ return PDI_MONTHLY[m] || 0; }});

            if (charts.combo) charts.combo.destroy();
            charts.combo = new Chart(document.getElementById("chartCombo"), {{
                data: {{ labels: months, datasets: [
                    {{ type: "line", label: "GitHub private contributions", data: ghPriv, yAxisID: "yGh",
                       borderColor: privColor, backgroundColor: privColor, fill: false, tension: 0.25, pointRadius: 0, borderWidth: 2,
                       hidden: !Object.keys(GH_PRIVATE_MONTHLY).length }},
                    {{ type: "line", label: "GitHub public contributions", data: gh, yAxisID: "yGh",
                       borderColor: "#4d8eff", backgroundColor: "rgba(77,142,255,0.14)", fill: true, tension: 0.25, pointRadius: 0, borderWidth: 2 }},
                    {{ type: "line", label: "PDI progress updates", data: pdi, yAxisID: "yGh",
                       borderColor: "#ec4899", borderWidth: 2, pointRadius: 0, tension: 0.25, borderDash: [5, 3] }},
                    {{ type: "line", label: "IESB subjects (approved + in progress)", data: iesb, yAxisID: "yCount",
                       borderColor: "#f59e0b", borderWidth: 2, pointRadius: 0, tension: 0.2, stepped: true }},
                    {{ type: "bar", label: "Courses completed", data: crs, yAxisID: "yCount",
                       backgroundColor: "#4ade80", borderRadius: 3 }}
                ] }},
                options: {{ responsive: true, maintainAspectRatio: false,
                    interaction: {{ mode: "index", intersect: false }},
                    plugins: {{ legend: {{ position: "top", labels: {{ boxWidth: 12, font: {{ size: 10 }} }} }} }},
                    scales: {{
                        x: {{ ticks: {{ maxTicksLimit: 12 }} }},
                        yGh: {{ type: "linear", position: "left", beginAtZero: true, title: {{ display: true, text: "GitHub", color: "#4d8eff" }} }},
                        yCount: {{ type: "linear", position: "right", beginAtZero: true, grid: {{ drawOnChartArea: false }}, ticks: {{ precision: 0, stepSize: 1 }}, title: {{ display: true, text: "IESB / Courses", color: "#8c909f" }} }}
                    }} }}
            }});
        }}

        // ---- Theme: dark by default, "light" is a saved choice (key: theme) ----
        function applyTheme(theme) {{
            if (theme === "light") document.documentElement.setAttribute("data-theme", "light");
            else document.documentElement.removeAttribute("data-theme");
            setThemeUI();
            applyChartTheme();
        }}
        function toggleTheme() {{
            var next = isLight() ? "dark" : "light";
            try {{ localStorage.setItem("theme", next); }} catch (e) {{}}
            applyTheme(next);
            // rebuild charts so colors/grids match the new theme
            Object.keys(charts).forEach(function(k) {{ if (charts[k]) charts[k].destroy(); }});
            charts = {{}};
            buildCharts();
            loadGitHub();
        }}
        setThemeUI();

        window.onload = function() {{ updateStatistics(); buildCharts(); loadGitHub(); loadGoals(); }};
    </script>
</body>
</html>
"""


def dash_html(
    data,
    output_file,
    transcript=None,
    pdi_monthly=None,
    gh_private_monthly=None,
    goals_api_url="",
    priority_goals=(),
):
    df = load_data(data)
    html_content = generate_dash_html(
        df,
        transcript=transcript,
        pdi_monthly=pdi_monthly,
        gh_private_monthly=gh_private_monthly,
        goals_api_url=goals_api_url,
        priority_goals=priority_goals,
    )
    save_html(output_file=output_file, content=html_content)

# fetch_stars.py - batch LO: fetch the wikitext of the twelve target stars' Wikipedia pages (raw) and pull the
# Starbox coordinates (J2000 right ascension, declination) and distance out of them. Writes only under _work\web
# and _work\stars_LO.tsv. Python 3.11. Run: python fetch_stars.py [--offline]
import os, re, sys, urllib.request, urllib.parse, time

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")
PAGES = [
	("ALPHA_CENTAURI", "Alpha Centauri"),
	("BARNARDS_STAR", "Barnard's Star"),
	("EPSILON_ERIDANI", "Epsilon Eridani"),
	("ROSS_128", "Ross 128"),
	("TAU_CETI", "Tau Ceti"),
	("TEEGARDENS_STAR", "Teegarden's Star"),
	("LALANDE_21185", "Lalande 21185"),
	("GLIESE_1061", "GJ 1061"),
	("LUYTENS_STAR", "Luyten's Star"),
	("WOLF_1061", "Wolf 1061"),
	("GLIESE_1002", "GJ 1002"),
	("TRAPPIST_1", "TRAPPIST-1"),
]


def fetch(title):
	path = os.path.join(WEB, title.replace("'", "") + ".wiki")
	if os.path.exists(path) or "--offline" in sys.argv:
		return open(path, encoding="utf-8").read(), path
	url = "https://en.wikipedia.org/w/index.php?action=raw&title=" + urllib.parse.quote(title.replace(" ", "_"))
	req = urllib.request.Request(url, headers={"User-Agent": "mod-data-tool/1.0 (offline star table)"})
	data = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
	os.makedirs(WEB, exist_ok=True)
	open(path, "w", encoding="utf-8").write(data)
	time.sleep(1)
	return data, path


def first(rx, text):
	m = re.search(rx, text)
	return m and m.group(1).strip() or ""


def parse_ra(s):
	# {{RA|14|39|36.49400}}
	m = re.search(r"\{\{\s*(?:RA|right ascension)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)", s)
	if not m:
		return None
	h, mi, se = [float(x) for x in m.groups()]
	return (h + mi / 60 + se / 3600) * 15.0


def parse_dec(s):
	# {{DEC|-60|50|02.3737}}  (unicode minus too)
	s = s.replace("−", "-")
	m = re.search(r"\{\{\s*(?:DEC|declination)\s*\|\s*([+-]?[\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)", s)
	if not m:
		return None
	d, mi, se = m.groups()
	neg = d.strip().startswith("-")
	v = abs(float(d)) + float(mi) / 60 + float(se) / 3600
	return -v if neg else v


def main():
	rows = []
	for key, title in PAGES:
		text, path = fetch(title)
		ra = first(r"\|\s*ra\d?\s*=\s*([^\n]*)", text)
		dec = first(r"\|\s*dec\d?\s*=\s*([^\n]*)", text)
		dist = first(r"\|\s*dist_ly\d?\s*=\s*([^\n]*)", text)
		rows.append((key, title, parse_ra(ra), parse_dec(dec), ra, dec, dist[:60]))
	out = os.path.join(HERE, "stars_LO.tsv")
	f = open(out, "w", encoding="utf-8")
	f.write("key\tpage\tra_deg\tdec_deg\tra_raw\tdec_raw\tdist_ly_raw\n")
	for r in rows:
		f.write("%s\t%s\t%s\t%s\t%s\t%s\t%s\n" % (r[0], r[1], r[2] is None and "?" or "%.4f" % r[2],
			r[3] is None and "?" or "%.4f" % r[3], r[4], r[5], r[6]))
	f.close()
	for r in rows:
		print(r[0], r[2] is None and "?" or "%.3f" % r[2], r[3] is None and "?" or "%.3f" % r[3], r[6])


main()

import json, random
import transport as t
t.save_routes(t.build_routes())
routes = t.load_routes()
random.seed(7)
rids = list(routes)
wts = [len(rids) - i + 5 for i in range(len(rids))]
ok = 0
for n in random.sample(range(4000, 4700), 700):
    ok += t.book_seat(routes, "S26CSEU%d" % n, random.choices(rids, wts)[0]).startswith("Seat")
print("=== TEST RUN ===")
print("Valid booking :", t.book_seat(routes, "S26CSEU3507", "R25"))
print("Duplicate     :", t.book_seat(routes, "S26CSEU3507", "R24"))
print("Bad student ID:", t.book_seat(routes, "XYZ", "R01"))
print("Bad route     :", t.book_seat(routes, "S26CSEU3518", "R99"))
total, fb = t.fleet_summary(routes)
full = [r for r in routes.values() if r.seats_left() == 0]
if full:
    print("Full bus      :", t.book_seat(routes, "S26CSEU3518", full[0].rid))
print("Search Ballabgarh ->", [r.rid for r in t.search_area(routes, "Ballabgarh")])
b = t.recommend(routes, "Sector 15")
print("Best for Sector 15 ->", b.rid if b else "none")
rows = t.occupancy(routes)
print("Top 3 occupancy:", [(r[0], r[5]) for r in rows[:3]])
t.save_bookings(routes)
tot = sum(r[3] for r in rows)
st = dict(idinfo=str(t.id_info("S26CSEU3507")), rec=total, fb=fb, total=tot, cap=sum(r[4] for r in rows), avg=round(sum(r[5] for r in rows) / len(rows)),
          full=len(full), n=len(rows), top=rows[0], low=rows[-1], rows=rows[:10])
json.dump(st, open("summary.json", "w"))
print("Total bookings", tot, "| Avg occupancy", st["avg"], "% | Full buses", len(full))

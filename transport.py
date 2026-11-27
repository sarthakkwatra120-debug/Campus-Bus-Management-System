"""Campus Bus / Transport Management System
Sarthak Kwatra (S26CSEU3507) | Bennett University | 2026CSAE100"""
import csv

AREAS = ["Sector 15", "Sector 16", "Sector 21", "Sector 28", "Sector 37", "NIT 1", "NIT 3",
         "NIT 5", "Old Faridabad", "Ballabgarh", "Badarpur Border", "Neelam Chowk", "Sector 55",
         "Sector 86", "Greater Faridabad", "Palla", "Sainik Colony", "Surajkund", "Sector 9",
         "Sector 12", "Sector 31", "Sector 46", "Mathura Road", "Dabua Colony", "Sector 17"]


class Person:                                   # base class
    def __init__(self, pid, name):
        self.pid, self.name = pid, name


class Student(Person):                          # inheritance
    def __init__(self, pid, name, area):
        super().__init__(pid, name)
        self.area = area


class Route:
    def __init__(self, rid, bus, stops, cap=40, pickup="07:15", arrive="08:00", leave="18:00"):
        self.rid, self.bus, self.stops, self.cap = rid, bus, stops, cap
        self.pickup, self.arrive, self.leave = pickup, arrive, leave
        self.__booked = []                      # private -> encapsulation

    def seats_left(self):
        return self.cap - len(self.__booked)

    def booked(self):
        return len(self.__booked)

    def passengers(self):
        return list(self.__booked)

    def book(self, sid):
        if self.seats_left() == 0:
            return "FULL"
        self.__booked.append(sid)
        return "OK"


def build_routes():                             # sample routes (replace routes.csv with real data)
    routes = {}
    for i, area in enumerate(AREAS, 1):
        rid = "R%02d" % i
        routes[rid] = Route(rid, "BU-%02d" % i, [area, AREAS[i % len(AREAS)], "Bennett Campus"])
    return routes


def save_routes(routes, fn="routes.csv"):
    with open(fn, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["route", "bus", "stops", "capacity", "pickup", "arrive", "leave"])
        for r in routes.values():
            w.writerow([r.rid, r.bus, "|".join(r.stops), r.cap, r.pickup, r.arrive, r.leave])


def load_routes(fn="routes.csv"):
    routes = {}
    with open(fn) as f:
        for row in csv.DictReader(f):
            try:
                cap = int(row["capacity"])
            except ValueError:                      # bad row in CSV: skip it
                print("Skipping bad row:", row["route"])
                continue
            routes[row["route"]] = Route(row["route"], row["bus"], row["stops"].split("|"),
                                         cap, row["pickup"], row["arrive"], row["leave"])
    return routes


def save_bookings(routes, fn="bookings.csv"):
    with open(fn, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["student_id", "route"])
        for r in routes.values():
            for sid in r.passengers():
                w.writerow([sid, r.rid])


def load_bookings(routes, fn="bookings.csv"):
    try:
        with open(fn) as f:
            for row in csv.DictReader(f):
                routes[row["route"]].book(row["student_id"])
    except FileNotFoundError:
        pass                                    # first run: no bookings yet


def search_area(routes, area):
    area = area.strip().lower()
    return [r for r in routes.values() if any(area in s.lower() for s in r.stops)]


def book_seat(routes, sid, rid):                # decision tree (Activity 5)
    sid, rid = sid.strip().upper(), rid.strip().upper()
    if len(sid) != 11 or not sid.startswith("S26"):
        return "Invalid student ID"
    if rid not in routes:
        return "Route not found"
    if any(sid in r.passengers() for r in routes.values()):
        return "Student already has a seat"
    if routes[rid].book(sid) == "FULL":
        return "Bus full - try another route"
    return "Seat booked on " + rid


def recommend(routes, area):                    # rule-based: most free seats
    options = [r for r in search_area(routes, area) if r.seats_left() > 0]
    return max(options, key=lambda r: r.seats_left()) if options else None


def occupancy(routes):                          # analysis (Activity 7)
    rows = [(r.rid, r.bus, r.stops[0], r.booked(), r.cap, round(100 * r.booked() / r.cap))
            for r in routes.values()]
    return sorted(rows, key=lambda x: x[5], reverse=True)


def id_info(sid):                               # string slicing: S26CSEU3507
    return sid[1:3], sid[3:7], sid[7:]          # year, branch, number


def count_booked(rlist):                        # recursion
    if not rlist:
        return 0
    return rlist[0].booked() + count_booked(rlist[1:])


def fleet_summary(routes):                      # lambda, filter, map
    full = list(filter(lambda r: r.seats_left() == 0, routes.values()))
    buses = list(map(lambda r: r.bus, full))
    return count_booked(list(routes.values())), buses


def first_free_route(routes, area):             # loop control: continue / break
    found = None
    for r in search_area(routes, area):
        if r.seats_left() == 0:
            continue
        found = r
        break
    return found


def timetable(r):                               # zip
    return list(zip(("Pickup", "Reach campus", "Leave campus"), (r.pickup, r.arrive, r.leave)))


def menu(routes):
    while True:
        print("\n1 View routes | 2 Search area | 3 Book seat | 4 Occupancy report | 5 Exit")
        try:
            ch = input("Choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if ch == "1":
            for n, r in enumerate(routes.values(), 1):
                print(n, r.rid, r.bus, " -> ".join(r.stops), "|", r.seats_left(), "seats left")
                print("   ", timetable(r))
        elif ch == "2":
            area = input("Your area: ")
            found = search_area(routes, area)
            for r in found:
                print(r.rid, r.bus, " -> ".join(r.stops), r.seats_left(), "seats left")
            best = recommend(routes, area)
            print("No route found" if not found else "Best option: " + (best.rid if best else "all full"))
        elif ch == "3":
            sid = input("Student ID: ")
            msg = book_seat(routes, sid, input("Route (e.g. R05): "))
            print(msg)
            if msg.startswith("Seat"):
                year, branch, num = id_info(sid.strip().upper())
                print("Batch 20" + year, branch, "student", num)
        elif ch == "4":
            for row in occupancy(routes):
                print(row)
        elif ch == "5":
            break
        else:
            print("Invalid choice, enter 1-5")


if __name__ == "__main__":
    try:
        routes = load_routes()
    except FileNotFoundError:
        routes = build_routes()
        save_routes(routes)
    load_bookings(routes)
    try:
        menu(routes)
    finally:
        save_bookings(routes)                   # always saved, even on error

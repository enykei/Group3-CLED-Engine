import sys


class Err(Exception):
    """A user-facing error (bad input,illegal transition, etc)"""


class Node:
    def __init__(self, k, v):
        self.k, self.v, self.l, self.r, self.h = k, v, None, None, 1


def _h(n):
    return n.h if n else 0


class BST:
    def __init__(self, avl=False):
        self.root, self.avl, self.rot = None, avl, []

    def _node(self, k):
        n = self.root
        while n and n.k != k:
            n = n.l if k < n.k else n.r
        return n

    def find(self, k):
        n = self._node(k)
        return n.v if n else None

    def insert(self, k, v):
        if self._node(k):
            return False
        self.root = self._ins(self.root, k, v)
        return True

    def delete(self, k):
        # handling three cases: leaf, one child, two children
        n = self._node(k)
        if not n:
            return None
        case = "two-child" if n.l and n.r else "one-child" if n.l or n.r else "leaf"
        self.root = self._del(self.root, k)
        return case

    def _ins(self, n, k, v):
        if not n:
            return Node(k, v)
        if k < n.k:
            n.l = self._ins(n.l, k, v)
        else:
            n.r = self._ins(n.r, k, v)
        return self._fix(n)

    def _del(self, n, k):
        if k < n.k:
            n.l = self._del(n.l, k)
        elif k > n.k:
            n.r = self._del(n.r, k)
        else:
            if not n.l:
                return n.r
            if not n.r:
                return n.l
            m = n.r
            while m.l:
                m = m.l
            n.k, n.v = m.k, m.v
            n.r = self._del(n.r, m.k)
        return self._fix(n)

    def _rot(self, n, d):
        self.rot.append("%s@%s" % (d, n.k))
        if d == "R":
            c = n.l
            n.l = c.r
            c.r = n
        else:
            c = n.r
            n.r = c.l
            c.l = n
        n.h = 1 + max(_h(n.l), _h(n.r))
        c.h = 1 + max(_h(c.l), _h(c.r))
        return c

    def _fix(self, n):
        n.h = 1 + max(_h(n.l), _h(n.r))
        if self.avl:
            b = _h(n.l) - _h(n.r)
            if b > 1:
                if _h(n.l.l) < _h(n.l.r):
                    n.l = self._rot(n.l, "L")
                n = self._rot(n, "R")
            elif b < -1:
                if _h(n.r.r) < _h(n.r.l):
                    n.r = self._rot(n.r, "R")
                n = self._rot(n, "L")
        return n

    def inorder(self):
        out = []

        def walk(n):
            if n:
                walk(n.l)
                out.append((n.k, n.v))
                walk(n.r)
        walk(self.root)
        return out

    def show(self):
        def f(n):
            if not n:
                return "."
            return n.k if not n.l and not n.r else "(%s %s %s)" % (f(n.l), n.k, f(n.r))
        return f(self.root)


class Vehicle:
    def __init__(self, id, loc, caps):
        self.id, self.loc, self.caps, self.busy, self.task = id, loc, caps, False, None


class _LN:
    def __init__(self, v):
        self.v, self.next = v, None


class VehicleList:
    # Singly linked list of vehicles

    def __init__(self):
        self.head = None

    def __iter__(self):
        n = self.head
        while n:
            yield n.v
            n = n.next

    def insert(self, v):
        n = _LN(v)
        if not self.head:
            self.head = n
            return
        t = self.head
        while t.next:
            t = t.next
        t.next = n

    def find(self, id):
        for v in self:
            if v.id == id:
                return v
        return None

    # status updates (busy, loc, task)
    def update(self, id, **fields):
        v = self.find(id)
        if not v:
            return False
        for k, x in fields.items():
            setattr(v, k, x)
        return True

    def delete(self, id):
        prev, n = None, self.head
        while n and n.v.id != id:
            prev, n = n, n.next
        if not n:
            return False
        if prev:
            prev.next = n.next
        else:
            self.head = n.next
        return True


class Queue:
    # FIFO queue of pending requests

    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def __len__(self):
        return self.size

    def __iter__(self):
        n = self.head
        while n:
            yield n.v
            n = n.next

    def enqueue(self, x):
        n = _LN(x)
        if self.tail:
            self.tail.next = n
        else:
            self.head = n
        self.tail = n
        self.size += 1

    def dequeue(self):
        n = self.head
        if not n:
            return None
        self.head = n.next
        if not self.head:
            self.tail = None
        self.size -= 1
        return n.v

    def peek(self):
        return self.head.v if self.head else None

    def remove(self, x):     # cancellation
        prev, n = None, self.head
        while n and n.v != x:
            prev, n = n, n.next
        if not n:
            return False
        if prev:
            prev.next = n.next
        else:
            self.head = n.next
        if n is self.tail:
            self.tail = prev
        self.size -= 1
        return True


class Heap:

    def __init__(self, key=lambda x: x):
        self.a, self.key = [], key

    def __len__(self):
        return len(self.a)

    def peek(self):
        return self.a[0] if self.a else None

    def push(self, x):
        self.a.append(x)
        self._up(len(self.a) - 1)

    def pop(self):
        return self._rm(0) if self.a else None

    def remove(self, x):
        for i, y in enumerate(self.a):
            if y == x:
                self._rm(i)
                return True
        return False

    def _rm(self, i):
        a = self.a
        x, last = a[i], a.pop()
        if i < len(a):
            a[i] = last
            self._up(i)
            self._down(i)
        return x

    def _up(self, i):
        a, k = self.a, self.key
        while i and k(a[i]) < k(a[(i - 1) // 2]):
            p = (i - 1) // 2
            a[i], a[p] = a[p], a[i]
            i = p

    def _down(self, i):
        a, k, n = self.a, self.key, len(self.a)
        while True:
            m = i
            for c in (2 * i + 1, 2 * i + 2):
                if c < n and k(a[c]) < k(a[m]):
                    m = c
            if m == i:
                return
            a[i], a[m] = a[m], a[i]
            i = m


class Graph:  # unidrected graph

    def __init__(self):
        self.adj, self.closed = {}, set()

    @staticmethod
    def _e(u, v):
        return (min(u, v), max(u, v))

    def add_road(self, u, v, w):
        if not isinstance(w, int) or w < 0:
            raise Err("road weight should be a non-negative integer")
        if u == v:
            raise Err("a road must join two different vertices")
        if any(n == v for n, _ in self.adj.get(u, [])):
            raise Err("duplicate road %s-%s" % (u, v))
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, []).append((u, w))

    def set_closed(self, u, v, closed):
        if not any(n == v for n, _ in self.adj.get(u, [])):
            raise Err("no road %s-%s" % (u, v))
        if (self._e(u, v) in self.closed) == closed:
            raise Err("road %s-%s is already %s" %
                      (u, v, "closed" if closed else "open"))
        (self.closed.add if closed else self.closed.remove)(self._e(u, v))

    # Dijkstra it returns the cost and the path, if reachable.
    def route(self, s, t):
        for x in (s, t):
            if x not in self.adj:
                raise Err("unknown vertex %s" % x)
        dist, prev, done, h = {s: 0}, {}, set(), Heap()
        h.push((0, s))
        while len(h):
            d, u = h.pop()
            if u in done:
                continue
            done.add(u)
            if u == t:
                break
            for v, w in self.adj[u]:
                if self._e(u, v) in self.closed:
                    continue
                if d+w < dist.get(v, float("inf")):
                    dist[v], prev[v] = d + w, u
                    h.push((d+w, v))
        if t not in done:
            return None
        p = [t]
        while p[-1] != s:
            p.append(prev[p[-1]])
        return dist[t], p[::-1]


class _DN:
    def __init__(self, ev, text):
        self.ev, self.text, self.prev, self.next = ev, text, None, None


class AuditLog:  # appending doubly linked list.

    def __init__(self):
        self.head = self.tail = None

    def append(self, ev, text):
        n = _DN(ev, text)
        n.prev = self.tail
        if self.tail:
            self.tail.next = n
        else:
            self.head = n
        self.tail = n

    def __iter__(self):
        n = self.head
        while n:
            yield n
            n = n.next


class Request:
    def __init__(self, id, kind, dest, seq, urg=0, pkg=None):
        self.id, self.kind, self.dest, self.seq, self.urg, self.pkg = id, kind, dest, seq, urg, pkg
        self.state, self.veh, self.route = "pending", None, None


class Engine:
    def __init__(self):
        self.g, self.pk, self.vs = Graph(), BST(), VehicleList()
        self.rq = Queue()
        self.em = Heap(lambda r: (-r.urg, r.seq))
        self.reqs = {}
        self.log, self.ev, self.seq = AuditLog(), 0, 0

    def run(self, line):
        line = line.strip()
        if not line or line.startswith("#"):
            return ""
        self.ev += 1
        t = line.split()
        try:
            f = getattr(self, "c_" + t[0].lower(),
                        None) if t[0].isalpha() else None
            if not f:
                raise Err("unknown command '%s'" % t[0])
            if len(t) - 1 != f.__code__.co_argcount - 1:
                raise Err("usage: " + f.__doc__)
            out = f(*t[1:])
            self.log.append(self.ev, "OK  %s -> %s" %
                            (line, out.split("\n")[0]))
        except Err as e:
            out = "ERROR: %s" % e
            self.log.append(self.ev, "ERR %s -> %s" % (line, e))
        except Exception as e:
            out = "ERROR: internal error (%s)" % e
            self.log.append(self.ev, "ERR %s -> internal error" % line)
        return "[%d] %s" % (self.ev, out)

    @staticmethod
    def _int(x, what):
        try:
            return int(x)
        except ValueError:
            raise Err("%s must be an integer, got '%s'" % (what, x))

    def _vertex(self, x):
        if x not in self.g.adj:
            raise Err("unknown vertex %s" % x)

    def _req(self, id):
        if id not in self.reqs:
            raise Err("unknown request %s" % id)
        return self.reqs[id]

    def _new_req(self, r):
        self.reqs[r.id] = r

    # below are setup commands
    def c_road(self, a, b, w):
        """ROAD vertexA vertexB travelTime"""
        self.g.add_road(a, b, self._int(w, "travel time"))
        return "road %s-%s added (%s)" % (a, b, w)

    def c_vehicle(self, id, loc, caps):
        # VEHICLE id vertex R|E|RE
        if self.vs.find(id):
            raise Err("duplicate vehicle ID %s" % id)
        self._vertex(loc)
        if caps.upper() not in ("R", "E", "RE", "ER"):
            raise Err("capabilities must be R, E or RE")
        self.vs.insert(Vehicle(id, loc, "".join(
            c for c in "RE" if c in caps.upper())))
        return "vehicle %s added at %s" % (id, loc)

    def c_delvehicle(self, id):
        # DELVEHICLE id
        v = self.vs.find(id)
        if not v:
            raise Err("unknown vehicle %s" % id)
        if v.busy:
            raise Err("vehicle %s is busy" % id)
        self.vs.delete(id)
        return "vehicle %s deleted" % id

    def c_package(self, id, dest):
        # PACKAGE id destination
        if self.pk.find(id) is not None:
            raise Err("duplicate package ID %s" % id)
        self._vertex(dest)
        self.pk.insert(id, dest)
        return "package %s added (dest %s)" % (id, dest)

    def c_delpackage(self, id):
        # DELPACKAGE id
        if self.pk.find(id) is None:
            raise Err("unknown package %s" % id)
        for r in self.reqs.values():
            if r.pkg == id and r.state in ("pending", "assigned"):
                raise Err("package %s is used by %s request %s" %
                          (id, r.state, r.id))
        return "package %s deleted (%s case)" % (id, self.pk.delete(id))

    def c_avl(self, mode):
        # AVL ON|OFF   (only while the package index is empty)
        if mode.upper() not in ("ON", "OFF"):
            raise Err("usage: " + self.c_avl.__doc__)
        if self.pk.root:
            raise Err("AVL mode can only change while the package index is empty")
        self.pk.avl = mode.upper() == "ON"
        return "AVL balancing %s" % mode.upper()

    # requests
    def c_routine(self, id, pkg):
        """ROUTINE requestID packageID"""
        if id in self.reqs:
            raise Err("duplicate request ID %s" % id)
        dest = self.pk.find(pkg)
        if dest is None:
            raise Err("unknown package %s" % pkg)
        self.seq += 1
        r = Request(id, "routine", dest, self.seq, pkg=pkg)
        self._new_req(r)
        self.rq.enqueue(r)
        return "routine request %s queued (package %s -> %s)" % (id, pkg, dest)

    def c_emergency(self, id, dest, urgency):
        """EMERGENCY requestID destination urgency(1-5)"""
        if id in self.reqs:
            raise Err("duplicate request ID %s" % id)
        self._vertex(dest)
        u = self._int(urgency, "urgency")
        if not 1 <= u <= 5:
            raise Err("urgency must be between 1 and 5")
        self.seq += 1
        r = Request(id, "emergency", dest, self.seq, urg=u)
        self._new_req(r)
        self.em.push(r)
        return "emergency request %s queued (dest %s, urgency %d)" % (id, dest, u)

    def _best(self, r, cap, avail):
        """Cheapest eligible available vehicle for r (ties: smaller vehicle ID)."""
        c = []
        for v in avail:
            if cap in v.caps:
                x = self.g.route(v.loc, r.dest)
                if x:
                    c.append((x[0], v.id, v, x[1]))
        if not c:
            return None
        b = min(c, key=lambda t: (t[0], t[1]))
        return b[0], b[2], b[3]

    def c_dispatch(self):
        """DISPATCH"""
        avail = [v for v in self.vs if not v.busy]
        pick, skipped = None, []
        while len(self.em) and not pick:               # emergencies first (heap order)
            r = self.em.pop()
            b = self._best(r, "E", avail)
            if b:
                pick = (r, b)
            else:
                skipped.append(r)
        for r in skipped:                              # bypassed ones keep their place
            self.em.push(r)
        if not pick:
            for r in self.rq:                          # routine FIFO order
                b = self._best(r, "R", avail)
                if b:
                    pick = (r, b)
                    self.rq.remove(r)
                    break
        if not pick:
            return "no assignment possible"
        r, (cost, v, path) = pick
        r.state, r.veh, r.route = "assigned", v.id, (cost, path)
        self.vs.update(v.id, busy=True, task=r.id)
        return "assigned %s to %s, route %s, cost %d" % (r.id, v.id, "-".join(path), cost)

    def c_complete(self, id):
        """COMPLETE requestID"""
        r = self._req(id)
        if r.state != "assigned":
            raise Err("illegal transition: %s is %s, not assigned" %
                      (id, r.state))
        self.vs.update(r.veh, busy=False, loc=r.dest, task=None)
        r.state = "completed"
        return "completed %s; vehicle %s now available at %s" % (id, r.veh, r.dest)

    def c_cancel(self, id):
        """CANCEL requestID"""
        r = self._req(id)
        if r.state != "pending":
            raise Err(
                "illegal transition: %s is %s, only pending can be cancelled" % (id, r.state))
        (self.rq if r.kind == "routine" else self.em).remove(r)
        r.state = "cancelled"
        return "cancelled %s" % id

    # map / routing
    def c_route(self, a, b):
        """ROUTE fromVertex toVertex"""
        x = self.g.route(a, b)
        return "unreachable: no route %s to %s" % (a, b) if not x else \
            "route %s, cost %d" % ("-".join(x[1]), x[0])

    def c_close(self, a, b):
        """CLOSE vertexA vertexB """
        self.g.set_closed(a, b, True)
        return "road %s-%s closed" % (a, b)

    def c_open(self, a, b):
        """OPEN vertexA vertexB """
        self.g.set_closed(a, b, False)
        return "road %s-%s reopened" % (a, b)

    # ---- inspection
    def c_requests(self):
        """REQUESTS"""
        L = ["requests: %d" % len(self.reqs)]
        for r in self.reqs.values():
            s = "%s %s %s dest=%s seq=%d" % (
                r.id, r.kind, r.state, r.dest, r.seq)
            s += " pkg=" + r.pkg if r.pkg else " urgency=%d" % r.urg
            if r.veh:
                s += " vehicle=%s route=%s cost=%d" % (
                    r.veh, "-".join(r.route[1]), r.route[0])
            L.append("  " + s)
        return "\n".join(L)

    def c_vehicles(self):
        # VEHICLES
        L = ["vehicles: %d" % sum(1 for _ in self.vs)]
        for v in self.vs:
            L.append("  %s at %s caps=%s %s" % (v.id, v.loc, v.caps,
                                                "busy(%s)" % v.task if v.busy else "available"))
        return "\n".join(L)

    def c_packages(self):
        # PACKAGES
        items = self.pk.inorder()
        return "\n".join(["packages: %d" % len(items)] + ["  %s -> %s" % kv for kv in items])

    def c_tree(self):
        # TREE
        return "package tree (AVL %s): %s\nrotations so far: %s" % (
            "on" if self.pk.avl else "off", self.pk.show(), ", ".join(self.pk.rot) or "none")

    def c_log(self):
        # LOG
        return "\n".join(["audit log:"] + ["  [%d] %s" % (n.ev, n.text) for n in self.log])


def main(argv):
    e, interactive = Engine(), False
    try:
        src = open(argv[1]) if len(argv) > 1 else sys.stdin
        interactive = len(argv) < 2 and sys.stdin.isatty()
    except OSError as x:
        print("cannot open %s: %s" % (argv[1], x.strerror))
        return 2
    for line in src:
        if line.strip().upper() in ("QUIT", "EXIT"):
            break
        if not interactive and line.strip():
            print("> "+line.strip())
        out = e.run(line)
        if out:
            print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

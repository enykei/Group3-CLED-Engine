import random
import unittest
from clede import Engine, BST, VehicleList, Vehicle, Queue, Heap, Graph, AuditLog, Err

MAP = ["ROAD A B 2", "ROAD B C 3", "ROAD A C 8",
       "ROAD C D 2", "ROAD B D 7"]   # reference map


def mk(*cmds):  # engine with the referance map.

    e = Engine()
    return e, [e.run(c) for c in list(MAP)+list(cmds)]


def last(e, *cmds):
    out = ""
    for c in cmds:
        out = e.run(c)
    return out


def balanced(n):
    if not n:
        return True
    return abs((n.l.h if n.l else 0) - (n.r.h if n.r else 0)) <= 1 and balanced(n.l) and balanced(n.r)


class TestBST(unittest.TestCase):
    def build(self, avl=False):
        t = BST(avl)
        for k in ["P4", "P2", "P6", "P1", "P3", "P5", "P7"]:
            t.insert(k, k.lower())
        return t

    def test_empty_and_duplicate(self):
        t = BST()
        self.assertIsNone(t.find("P1"))
        self.assertIsNone(t.delete("P1"))
        self.assertTrue(t.insert("P1", "a"))
        self.assertFalse(t.insert("P1", "b"))
        self.assertEqual(t.find("P1"), "a")

    def test_delete_cases(self):
        t = self.build()
        self.assertEqual(t.delete("P1"), "leaf")
        self.assertEqual(t.delete("P2"), "one-child")
        self.assertEqual(t.delete("P4"), "two-child")
        self.assertEqual([k for k, _ in t.inorder()], ["P3", "P5", "P6", "P7"])
        self.assertIsNone(t.find("P4"))
        self.assertIsNone(t.delete("P4"))

    def test_plain_bst_not_balanced(self):
        t = BST()
        for k in ["P1", "P2", "P3", "P4"]:
            t.insert(k, 0)
        self.assertEqual(t.rot, [])
        self.assertFalse(balanced(t.root))


class TestAVL(unittest.TestCase):
    def test_four_rotation_cases(self):
        for keys, rot, root in [(["P1", "P2", "P3"], ["L@P1"], "P2"),
                                (["P3", "P2", "P1"], ["R@P3"], "P2"),
                                (["P3", "P1", "P2"], ["L@P1", "R@P3"], "P2"),
                                (["P1", "P3", "P2"], ["R@P3", "L@P1"], "P2")]:
            t = BST(True)
            for k in keys:
                t.insert(k, 0)
            self.assertEqual(t.rot, rot)
            self.assertEqual(t.root.k, root)

    def test_stress_insert_delete_stays_balanced(self):
        rnd = random.Random(7)
        keys = ["K%03d" % i for i in range(300)]
        rnd.shuffle(keys)
        t = BST(True)
        for k in keys:
            self.assertTrue(t.insert(k, 1))
            self.assertTrue(balanced(t.root))
        rnd.shuffle(keys)
        for k in keys[:200]:
            self.assertIsNotNone(t.delete(k))
            self.assertTrue(balanced(t.root))
        left = sorted(keys[200:])
        self.assertEqual([k for k, _ in t.inorder()], left)

    def test_command_level(self):
        e = Engine()
        e.run("ROAD A B 1")
        self.assertIn("ON", e.run("AVL ON"))
        for p in ["P1", "P2", "P3"]:
            e.run("PACKAGE %s A" % p)
        self.assertIn("(P1 P2 P3)", e.run("TREE"))
        self.assertIn("ERROR", e.run("AVL OFF"))


class TestHeap(unittest.TestCase):
    def test_priority_and_ties(self):
        h = Heap(lambda r: (-r[0], r[1]))
        self.assertIsNone(h.pop())
        self.assertIsNone(h.peek())
        for r in [(3, 1), (5, 2), (3, 3), (5, 4), (1, 5)]:
            h.push(r)
        self.assertEqual([h.pop() for _ in range(5)], [
                         (5, 2), (5, 4), (3, 1), (3, 3), (1, 5)])

    def test_remove_and_stress(self):
        rnd = random.Random(3)
        h, vals = Heap(), list(range(100))
        rnd.shuffle(vals)
        for v in vals:
            h.push(v)
        for v in range(0, 100, 3):
            self.assertTrue(h.remove(v))
        self.assertFalse(h.remove(0))
        out = [h.pop() for _ in range(len(h))]
        self.assertEqual(out, [v for v in range(100) if v % 3])


class TestVehicleList(unittest.TestCase):
    def test_ops(self):
        L = VehicleList()
        for i in ("V1", "V2", "V3"):
            L.insert(Vehicle(i, "A", "RE"))
        self.assertEqual([v.id for v in L], ["V1", "V2", "V3"])
        self.assertEqual(L.find("V2").id, "V2")
        self.assertIsNone(L.find("V9"))
        self.assertTrue(L.update("V2", busy=True, loc="B"))
        self.assertTrue(L.find("V2").busy and L.find("V2").loc == "B")
        self.assertFalse(L.update("V9", busy=True))
        self.assertTrue(L.delete("V1"))     # head
        self.assertTrue(L.delete("V3"))     # tail
        self.assertFalse(L.delete("V3"))
        self.assertEqual([v.id for v in L], ["V2"])
        self.assertTrue(L.delete("V2"))
        self.assertEqual(list(L), [])


class TestQueue(unittest.TestCase):
    def test_fifo_and_empty(self):
        q = Queue()
        self.assertIsNone(q.dequeue())
        self.assertIsNone(q.peek())
        for x in (1, 2, 3):
            q.enqueue(x)
        self.assertEqual(q.peek(), 1)
        self.assertEqual(q.dequeue(), 1)
        self.assertTrue(q.remove(2))    # cancellation from the middle
        self.assertFalse(q.remove(2))
        q.enqueue(4)
        self.assertEqual([q.dequeue(), q.dequeue(), q.dequeue()], [3, 4, None])
        q.enqueue(5)
        self.assertEqual(len(q), 1)
        self.assertTrue(q.remove(5))
        q.enqueue(6)
        self.assertEqual(list(q), [6])


class TestGraph(unittest.TestCase):
    def graph(self):
        g = Graph()
        for u, v, w in [("A", "B", 2), ("B", "C", 3), ("A", "C", 8), ("C", "D", 2), ("B", "D", 7)]:
            g.add_road(u, v, w)
        return g

    def test_shortest_path(self):
        g = self.graph()
        self.assertEqual(g.route("A", "D"), (7, ["A", "B", "C", "D"]))
        self.assertEqual(g.route("D", "A"), (7, ["D", "C", "B", "A"]))
        self.assertEqual(g.route("B", "B"), (0, ["B"]))

    def test_errors_and_unreachable(self):
        g = self.graph()
        with self.assertRaises(Err):
            g.add_road("A", "X", -1)
        with self.assertRaises(Err):
            g.add_road("A", "B", 5)
        with self.assertRaises(Err):
            g.route("A", "Z")
        g.add_road("X", "Y", 1)
        self.assertIsNone(g.route("A", "Y"))

    def test_closures(self):
        g = self.graph()
        g.set_closed("B", "C", True)
        self.assertEqual(g.route("A", "D"), (9, ["A", "B", "D"]))
        g.set_closed("B", "D", True)
        self.assertEqual(g.route("A", "D"), (10, ["A", "C", "D"]))
        g.set_closed("C", "D", True)
        self.assertIsNone(g.route("A", "D"))
        g.set_closed("C", "D", False)
        self.assertEqual(g.route("A", "D"), (10, ["A", "C", "D"]))
        with self.assertRaises(Err):
            g.set_closed("C", "D", False)  # edge case checkings
        with self.assertRaises(Err):
            g.set_closed("A", "D", True)

    def test_commands(self):
        e, _ = mk()
        self.assertIn("A-B-C-D, cost 7", e.run("ROUTE A D"))
        e.run("CLOSE B C")
        self.assertIn("A-B-D, cost 9", e.run("ROUTE A D"))
        e.run("ROAD X Y 1")
        self.assertIn("unreachable", e.run("ROUTE A Y"))
        self.assertIn("ERROR", e.run("ROAD A B abc"))


class TestAuditLog(unittest.TestCase):
    def test_append_only(self):
        a = AuditLog()
        for i in range(1, 4):
            a.append(i, "e%d" % i)
        self.assertEqual([(n.ev, n.text)
                         for n in a], [(1, "e1"), (2, "e2"), (3, "e3")])
        self.assertIs(a.tail.prev.prev, a.head)
        self.assertFalse(any(hasattr(a, m)
                         for m in ("remove", "delete", "edit", "pop")))

    def test_engine_logs_everything(self):
        e, _ = mk("VEHICLE V1 A RE", "VEHICLE V1 A RE", "BOGUS", "DISPATCH")
        entries = [(n.ev, n.text) for n in e.log]
        self.assertEqual([x[0] for x in entries], list(range(1, 10)))
        self.assertTrue(entries[7][1].startswith("ERR"))  # error message
        self.assertTrue(entries[6][1].startswith("ERR"))
        before = list(entries)
        e.run("LOG")
        self.assertEqual(before, [(n.ev, n.text) for n in e.log][:9])


class TestDispatcher(unittest.TestCase):
    def test_reference_scenario(self):
        e, _ = mk("VEHICLE V1 A RE", "PACKAGE P1 C",
                  "ROUTINE R1 P1", "EMERGENCY E1 D 5")
        self.assertIn("assigned E1 to V1, route A-B-C-D, cost 7",
                      e.run("DISPATCH"))
        self.assertIn("busy(E1)", e.run("VEHICLES"))
        self.assertIn("V1 now available at D", e.run("COMPLETE E1"))
        self.assertIn("V1 at D caps=RE available", e.run("VEHICLES"))
        self.assertIn("R1 routine pending", e.run("REQUESTS"))
        self.assertIn("assigned R1 to V1, route D-C, cost 2",
                      e.run("DISPATCH"))

    def test_emergency_beats_routine_and_orders(self):
        e, _ = mk("VEHICLE V1 A RE", "PACKAGE P1 B", "ROUTINE R1 P1",
                  "EMERGENCY E1 C 3", "EMERGENCY E2 B 5", "EMERGENCY E3 D 5")
        self.assertIn("assigned E2", e.run("DISPATCH"))
        e.run("COMPLETE E2")
        self.assertIn("assigned E3", e.run("DISPATCH"))
        e.run("COMPLETE E3")
        self.assertIn("assigned E1", e.run("DISPATCH"))
        e.run("COMPLETE E1")
        self.assertIn("assigned R1", e.run("DISPATCH"))
        self.assertIn("no assignment possible", e.run("DISPATCH"))

    def test_routine_is_fifo(self):
        e, _ = mk("VEHICLE V1 A R", "PACKAGE P1 B", "PACKAGE P2 C",
                  "ROUTINE R2 P2", "ROUTINE R1 P1")
        self.assertIn("assigned R2", e.run("DISPATCH"))

    def test_vehicle_tie_broken_by_id(self):
        e, _ = mk("VEHICLE V2 A RE", "VEHICLE V1 A RE", "EMERGENCY E1 D 2")
        self.assertIn("assigned E1 to V1", e.run("DISPATCH"))
        self.assertIn("V2 at A caps=RE available", e.run("VEHICLES"))

    def test_shortest_route_vehicle_chosen(self):
        e, _ = mk("VEHICLE V1 A RE", "VEHICLE V2 C RE", "EMERGENCY E1 D 1")
        self.assertIn("assigned E1 to V2, route C-D, cost 2",
                      e.run("DISPATCH"))

    def test_bypass_unserviceable_keeps_order(self):
        e, _ = mk("ROAD X Y 1", "VEHICLE V1 A R", "VEHICLE V2 A E",
                  "PACKAGE P1 B", "PACKAGE P2 Y", "ROUTINE R1 P2", "ROUTINE R2 P1",
                  "EMERGENCY E1 Y 5", "EMERGENCY E2 B 4", "EMERGENCY E3 B 4")
        self.assertIn("assigned E2 to V2", e.run("DISPATCH"))
        self.assertIn("assigned R2 to V1", e.run("DISPATCH"))
        self.assertEqual(e.em.peek().id, "E1")
        self.assertEqual(e.rq.peek().id, "R1")
        self.assertIn("no assignment possible", e.run("DISPATCH"))
        out = e.run("REQUESTS")
        self.assertIn("E1 emergency pending", out)
        self.assertIn("E3 emergency pending", out)

    def test_capability_and_busy(self):
        e, _ = mk("VEHICLE V1 A R", "EMERGENCY E1 B 5",
                  "PACKAGE P1 B", "ROUTINE R1 P1")
        self.assertIn("assigned R1", e.run("DISPATCH"))
        self.assertIn("no assignment possible", e.run("DISPATCH"))
        self.assertIn("ERROR", e.run("DELVEHICLE V1"))

    def test_cancel(self):
        e, _ = mk("VEHICLE V1 A RE", "PACKAGE P1 B", "ROUTINE R1 P1", "ROUTINE R2 P1",
                  "EMERGENCY E1 B 5", "EMERGENCY E2 C 1")
        self.assertIn("cancelled E1", e.run("CANCEL E1"))
        self.assertIn("cancelled R1", e.run("CANCEL R1"))
        self.assertIn("assigned E2", e.run("DISPATCH"))
        e.run("COMPLETE E2")
        self.assertIn("assigned R2", e.run("DISPATCH"))
        self.assertEqual(len(e.em) + len(e.rq), 0)

    def test_empty_dispatch(self):
        e, _ = mk()
        self.assertIn("no assignment possible", e.run("DISPATCH"))

    def test_unreachable_for_all_vehicles(self):
        e, _ = mk("ROAD X Y 1", "VEHICLE V1 A RE", "EMERGENCY E1 Y 3")
        self.assertIn("no assignment possible", e.run("DISPATCH"))
        self.assertIn("E1 emergency pending", e.run("REQUESTS"))

    def test_closure_affects_dispatch(self):
        e, _ = mk("VEHICLE V1 A RE", "CLOSE B C", "CLOSE B D",
                  "CLOSE A C", "EMERGENCY E1 D 3")
        self.assertIn("no assignment possible", e.run("DISPATCH"))
        e.run("OPEN A C")
        self.assertIn("route A-C-D, cost 10", e.run("DISPATCH"))


class TestValidation(unittest.TestCase):
    def test_duplicates(self):
        e, _ = mk("VEHICLE V1 A RE", "PACKAGE P1 B", "ROUTINE R1 P1")
        for cmd in ["VEHICLE V1 B R", "PACKAGE P1 C", "ROUTINE R1 P1", "EMERGENCY R1 B 3",
                    "ROAD A B 9"]:
            self.assertIn("ERROR", e.run(cmd), cmd)

    def test_illegal_transitions(self):
        e, _ = mk("VEHICLE V1 A RE", "PACKAGE P1 B",
                  "ROUTINE R1 P1", "EMERGENCY E1 D 2")
        self.assertIn("ERROR", e.run("COMPLETE R1"))
        e.run("DISPATCH")
        self.assertIn("ERROR", e.run("CANCEL E1"))
        e.run("COMPLETE E1")
        self.assertIn("ERROR", e.run("COMPLETE E1"))
        self.assertIn("ERROR", e.run("CANCEL E1"))
        e.run("CANCEL R1")
        self.assertIn("ERROR", e.run("CANCEL R1"))
        self.assertIn("ERROR", e.run("COMPLETE R1"))

    def test_malformed_input(self):
        e, _ = mk("VEHICLE V1 A RE")
        for cmd in ["", "FOO", "ROAD A", "ROAD A B x", "VEHICLE V2 A Q", "VEHICLE V2 ZZ R",
                    "EMERGENCY E1 B 9", "EMERGENCY E1 B abc", "EMERGENCY E1 NOWHERE 3",
                    "ROUTINE R1 NOPE", "COMPLETE NOPE", "CANCEL NOPE", "DELVEHICLE NOPE",
                    "DELPACKAGE NOPE", "PACKAGE P1 NOWHERE", "ROUTE A NOWHERE", "DISPATCH extra",
                    "12345", "!!!"]:
            out = e.run(cmd)
            if cmd:
                self.assertIn("ERROR", out, cmd)
            else:
                self.assertEqual(out, "")

    def test_package_delete_protection(self):
        e, _ = mk("VEHICLE V1 A RE", "PACKAGE P1 B", "ROUTINE R1 P1")
        self.assertIn("ERROR", e.run("DELPACKAGE P1"))
        e.run("DISPATCH")
        self.assertIn("ERROR", e.run("DELPACKAGE P1"))
        e.run("COMPLETE R1")
        self.assertIn("deleted", e.run("DELPACKAGE P1"))
        e.run("PACKAGE P2 B")
        e.run("ROUTINE R2 P2")
        e.run("CANCEL R2")
        self.assertIn("deleted", e.run("DELPACKAGE P2"))

    def test_determinism(self):
        script = MAP + ["VEHICLE V2 A RE", "VEHICLE V1 A RE", "PACKAGE P1 D", "ROUTINE R1 P1",
                        "EMERGENCY E1 C 4", "DISPATCH", "DISPATCH", "COMPLETE E1", "DISPATCH",
                        "REQUESTS", "VEHICLES", "LOG"]

        def go():
            e = Engine()
            return [e.run(c) for c in script]
        self.assertEqual(go(), go())


if __name__ == "__main__":
    unittest.main(verbosity=2)

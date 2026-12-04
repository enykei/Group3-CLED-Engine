import random
import unittest
from clede import  Engine, BST, VehicleList, Vehicle, Queue, Heap, Graph, AuditLog, Err

MAP = ["ROAD A B 2", "ROAD B C 3", "ROAD A C 8",
       "ROAD C D 2", "ROAD B D 7"]   # reference map

def mk(*cmds): #engine with the referance map.
    
    e=Engine()
    return e,[e.run(c) for c in list(MAP)+list(cmds)]


def last(e, *cmds):
    out = ""
    for c in cmds:
        out=e.run(c)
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
        for u, v, w in [("A","B",2), ("B","C",3), ("A","C",8), ("C","D",2), ("B","D",7)]:
            g.add_road(u,v,w)
        return g

    def test_shortest_path(self):
        g =self.graph()
        self.assertEqual(g.route("A","D"), (7,["A", "B", "C", "D"]))
        self.assertEqual(g.route("D","A"), (7,["D", "C", "B", "A"]))
        self.assertEqual(g.route("B","B"), (0,["B"]))

    def test_errors_and_unreachable(self):
        g=self.graph()
        with self.assertRaises(Err):
            g.add_road("A","X",-1)
        with self.assertRaises(Err):
            g.add_road("A","B",5)                        
        with self.assertRaises(Err):
            g.route("A","Z")                              
        g.add_road("X","Y",1)
        self.assertIsNone(g.route("A", "Y"))             

    def test_closures(self):
        g = self.graph()
        g.set_closed("B","C",True)
        self.assertEqual(g.route("A","D"), (9, ["A","B","D"]))      
        g.set_closed("B","D",True)
        self.assertEqual(g.route("A","D"), (10, ["A","C","D"]))
        g.set_closed("C","D",True)
        self.assertIsNone(g.route("A","D"))                          
        g.set_closed("C","D",False)
        self.assertEqual(g.route("A","D"), (10, ["A","C","D"]))
        with self.assertRaises(Err):
            g.set_closed("C", "D", False)                  #edge case checkings
        with self.assertRaises(Err):
            g.set_closed("A", "D", True)                   

    def test_commands(self):
        e, _ = mk()
        self.assertIn("A-B-C-D, cost 7", e.run("ROUTE A D"))
        e.run("CLOSE B C")
        self.assertIn("A-B-D, cost 9", e.run("ROUTE A D"))
        e.run("ROAD X Y 1")
        self.assertIn("unreachable",e.run("ROUTE A Y"))
        self.assertIn("ERROR",e.run("ROAD A B abc"))

class TestAuditLog(unittest.TestCase):                    
    def test_append_only(self):
        a=AuditLog()
        for i in range(1,4):
            a.append(i,"e%d" % i)
        self.assertEqual([(n.ev,n.text) for n in a],[(1,"e1"), (2,"e2"), (3, "e3")])
        self.assertIs(a.tail.prev.prev,a.head)            
        self.assertFalse(any(hasattr(a,m) for m in ("remove","delete","edit","pop")))

    def test_engine_logs_everything(self):
        e, _ = mk("VEHICLE V1 A RE","VEHICLE V1 A RE","BOGUS","DISPATCH")
        entries=[(n.ev, n.text) for n in e.log]
        self.assertEqual([x[0] for x in entries], list(range(1, 10)))    
        self.assertTrue(entries[7][1].startswith("ERR"))                 #error message 
        self.assertTrue(entries[6][1].startswith("ERR"))                 
        before = list(entries)
        e.run("LOG")
        self.assertEqual(before,[(n.ev,n.text) for n in e.log][:9])    


if __name__ == "__main__":
    unittest.main(verbosity=2)

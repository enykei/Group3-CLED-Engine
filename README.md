# CLEDE – Campus Logistics and Emergency Dispatch Engine
CSCI 2304 Data Structures & Algorithms, Fall 2026 – Course Project Version 1

## Team (Group 3)
| Name | Student ID |
|------|-----------|
| Masud Eyubov | 21101 |
| Mahsun Alkhasov | 21103 |
| Maharram Zeynalov | 17212 |

## Language and version
Python 3.8 or newer (developed and tested with Python 3.12). Standard library only
(`sys` in the program; `unittest` and `random` in the tests). No third-party packages.

## Build, run, test
No compilation is needed. Optional syntax check: `python3 -m py_compile clede.py`

| Task | Command |
|------|---------|
| Run a command script | `python3 clede.py sample.txt` |
| Run interactively / piped | `python3 clede.py` (type commands; `QUIT` or Ctrl-D ends) |
| Run all tests (32 tests) | `python3 test_clede.py`  (or `python3 -m unittest -v`) |

Files: `clede.py` (engine + all data structures), `test_clede.py`, `sample.txt` (spec reference
scenario + error examples), `demo_bst.txt`, `demo_b1_avl.txt`, `demo_b2_closures.txt`.

## Command syntax
One command per line; command words are case-insensitive, IDs/vertex names are case-sensitive and
contain no spaces. Blank lines and lines starting with `#` are ignored. Every other line is one
simulation event with an increasing event number (shown as `[n]` in the output and in the log).

| Command | Meaning |
|---------|---------|
| `ROAD a b time` | add an undirected road (nonnegative integer time; duplicate/negative rejected) |
| `VEHICLE id vertex R\|E\|RE` | add vehicle with capabilities (R = routine, E = emergency) |
| `DELVEHICLE id` | delete an idle vehicle |
| `PACKAGE id destination` | add package to the BST index |
| `DELPACKAGE id` | delete package (rejected if used by a pending/assigned request) |
| `ROUTINE reqID packageID` | submit routine request (destination = package destination) |
| `EMERGENCY reqID destination urgency` | submit emergency request, urgency 1–5 |
| `DISPATCH` | assign the next serviceable request to the best vehicle, or report none possible |
| `COMPLETE reqID` | finish an assigned request; vehicle becomes available at the destination |
| `CANCEL reqID` | cancel a pending request |
| `ROUTE from to` | show shortest path and cost (or "unreachable") |
| `REQUESTS` / `VEHICLES` / `PACKAGES` | inspect state |
| `TREE` | show the package tree (in-order text form) and AVL rotations performed |
| `LOG` | print the audit log |
| `AVL ON\|OFF` | switch AVL balancing (bonus B-1; only while no packages exist) |
| `CLOSE a b` / `OPEN a b` | close / reopen a road (bonus B-2) |

## Design decisions (documented behaviour)
* **IDs:** vehicle, package and request IDs must be unique (request IDs are shared by routine and
  emergency). A package/vehicle ID can be reused after deletion; request IDs never are.
  Duplicate IDs, unknown IDs, bad numbers, wrong argument counts, unknown commands and illegal state
  transitions print `ERROR: ...`, are written to the log, and never crash the program.
* **Roads** are undirected. Duplicate roads and self-loops are rejected. Vertices exist once a road
  mentions them; vehicles, packages and emergencies must use existing vertices.
* **Dispatch:** highest-urgency serviceable emergency (ties by arrival), else earliest serviceable
  routine request. Unserviceable requests are bypassed and keep their place. The vehicle with the
  lowest Dijkstra cost wins; ties go to the smaller vehicle ID (string order). A request is
  serviceable if an available vehicle with the right capability has a route to its destination.
* **Complete** sets the vehicle location to the request destination and marks it available.
* **Audit log:** each command gets one log entry (`OK`/`ERR`, command text, first line of result),
  so event numbers have no gaps. The log (doubly linked list) has no edit/remove operation.

## Data structures 
`BST` ( with optional AVL), `VehicleList` (singly linked), `Queue` (linked FIFO), `Heap` (binary heap, also used as Dijkstra's priority queue), `Graph` (adjacency
lists + Dijkstra), `AuditLog` (doubly linked), `Engine` (dispatcher).
A Python `dict` is used only as raw storage (adjacency table, request registry by ID).

## Claimed bonuses
* **B-1 AVL package index** – demo: `python3 clede.py demo_b1_avl.txt` (shows LL/RR/LR/RL rotations
  and a rebalance after deletion). Tests: `TestAVL`.
* **B-2 Dynamic road closures** – demo: `python3 clede.py demo_b2_closures.txt` (route changes, then
  becomes unreachable, then recovers). Tests: `TestGraph.test_closures`, `test_commands`,
  `TestDispatcher.test_closure_affects_dispatch`.

deletion demo (empty, leaf, one-child, two-child): `python3 clede.py demo_bst.txt`.

## Member contributions
* **Masud Eyubov (21101):** BST and AVL package index (`TestBST`, `TestAVL`), package index commands,
  linked FIFO queue (`TestQueue`), vehicle linked list (`TestVehicleList`), binary heap (`TestHeap`).
* **Mahsun Alkhasov (21103):** dispatcher (`Engine._best`, `c_dispatch`), request completion,
  cancellation and listing (`c_complete`, `c_cancel`, `c_requests`), and the dispatcher and
  validation tests (`TestDispatcher`, `TestValidation`).
* **Maharram Zeynalov (17212):** engine log test (`TestAuditLog.test_engine_logs_everything`), the
  sample and bonus demo files (`sample.txt`, `demo_b2_closures.txt`), and this README.
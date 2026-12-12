---
name: design-principles
description: The 12 design principles that the planner, the builder, the worker and the reviewer read. Use when you design a change, add or split a module, move a decision, change who owns a value, or review code against the principles. It also loads for design work outside a plan.
---

# Design principles

This skill is the source for a new design and for a refactor. Read it before you add a
module, split a module, move a decision, change who owns a value, or change how two layers
talk.

Follow a principle. A rule in the project's own instructions holds when it conflicts with a
principle. A section "Where it does not apply" is part of the principle. Following that
section is not a break.

Break a principle only when it cannot hold for this change. Name the principle, the reason
and the scope. Record the break in `design.md`.

These are ordinary industry practices. The examples below are general software examples.
A project states its own version of the principles in its specs.

## Who reads this skill, and why

- The planner reads the principles before it designs a change. Each decision in
  `design.md` names the principles that it applies. A decision that breaks a principle
  names the principle and gives the reason.
- The builder names in each brief the principles that the stage touches.
- The worker reads those principles before it edits.
- The reviewer checks the code against the principles. A break with no reason in
  `design.md` is a finding. A break with a reason is not a finding, unless the reason does
  not hold for the code as built.

## Separation of concerns

**The problem.** A module that decides two things changes for two reasons. A change to one
reason risks the other. In an order system, one reason is whether the order is valid. One
is how to price it. One is how to store it. When one class owns two of those reasons, a fix
to the price edits the validity check.

**The principle.** Give each module one reason to change.

**How to apply it.** Name the decisions in the system. If two decisions can change on
different days, put them in different modules. Draw the authority in one direction. If the
sentence that describes a module needs "and", split the module. You must be able to explain
each module in one sentence.

**Where it does not apply.** Do not split a module that has one decision and several
steps. A wizard with many pages is still one decision. It asks which page is current.
Extra types for each page add names and hide the sequence.

## One-way dependencies

**The problem.** When a lower layer calls a higher layer, or reads that layer's fields by
name, the lower layer cannot be understood alone. A cycle also hides the order of work. You
cannot tell which write happened first.

**The principle.** Dependencies point from the composition root toward the leaves. A layer
returns a value. It does not reach sideways for a fact, and it does not call upward to
apply a result.

**How to apply it.** The composition root is the one function that builds the objects and
calls them in order. Find each read of a global, a clock, or another module's field. If the
caller already knows that fact, pass it in as an argument. If the layer produces a decision
that another layer must store, return the decision. Let the root store it. Do not pass the
lower layer into the higher layer's constructor so that the higher layer can write the
result.

**Where it does not apply.** Do not make a new type whose only job is to hold locals that
one function unpacks on the next line. Those locals are already the explicit inputs. A
group of values earns a type when it crosses into another function and stays together
there. A shared blackboard that the project names as a standing exception stays as it is.
Do not add a global for a decision, or for a fact that the caller already holds.

## A consistent sample

**The problem.** A decision that reads a fact twice can see two values. The clock moves. A
setter runs between the reads. The two halves of the decision then disagree, and the log
shows a state that never existed. Example: a request handler reads the current time to
check that a token is valid, and reads it again to set the expiry. The token passes the
check and is already expired when it is stored.

**The principle.** For one decision, read each fact once. Use that observation everywhere
the decision needs it.

**How to apply it.** List the facts that the operation needs. Read each one into a local at
the right moment. Pass the locals down. Take the sample after the write that changes the
fact, and before the code that decides from it. When a write in the middle of the operation
changes a fact, either sample again after that write or keep the later read beside the
write. Check the return value of a setter before you treat it as the new state. A refusal
can leave the old state in place.

**Where it does not apply.** Do not sample a value that the operation has not produced yet.
The output of a later stage is not an input. Do not wrap the locals in a struct that no
second function accepts.

## Lifetime of state

**The problem.** Some data is true for as long as the object exists. Some data is true for
one operation. If you pass the second kind to the constructor, the object keeps a stale
copy. If you rebuild the object on every operation, you destroy the memory that the object
exists to keep.

**The principle.** Construct what lives with the object. Pass what lives for one operation
into the method that runs that operation.

**How to apply it.** For each new fact, ask how long it stays true. If it stays true until
the object dies, pass it to the constructor. If it can change on the next call, pass it to
the method. If many helpers need it, store it for the duration of the call. Do not add it
to the signature of every helper. A long list of separate arguments is a group that has not
been named. Name the group, and do not keep the list.

**Where it does not apply.** Do not put a one-call fact in the constructor to keep the
method small. The method has the right size when its arguments are the facts of the call.
For example, an HTTP client takes its base URL and its timeout in the constructor. It takes
the request body in the method.

## Values that make absence explicit

**The problem.** A bare number cannot say "this measurement is missing" when every number
in range is a real measurement. A second copy of the same fact, stored under another name,
drifts. Callers then disagree about which copy is current.

**The principle.** Represent a fact as a value with one owner. Encode "absent" outside the
legal range of the measurement. Put the test for absence on that value, once.

**How to apply it.** Pick the sentinel from outside the legal range. Do not use a legal
measurement as the sentinel. Write one predicate for the sentinel. Return the value object
from the owner. Let callers read the object. Delete extra getters that repeat the same
fields. When you rename the read, change every caller, and delete the old name in that same
change. Example: a discount of 0 percent is a real discount, so "no discount" is not 0. Use
a negative value, or an optional type, and one function `hasDiscount()`.

**Where it does not apply.** Do not invent a sentinel when the domain already has a
standard empty value that cannot collide. A missing fraction can be `NaN`, because a user
never enters `NaN` as a fraction. Do not make a copy into a second owner. A copy for one
operation is fine. A stored copy that later code updates on its own is a second source of
truth.

## Ports and adapters

**The problem.** Domain logic that calls a storage API, a network API, or a device API
cannot run without that outside world. Tests then need the outside world. A change of the
outside world edits the domain.

**The principle.** The domain depends on a small interface. An adapter implements the
interface and talks to the outside world.

**How to apply it.** The port names the domain operations, not the vendor operations. List
the operations that the domain needs from the outside. If the list is "save this" and "load
this", the port is those two operations. Put the vendor calls in the adapter. Pass the
adapter into the domain constructor. The root chooses the adapter. Keep policy out of the
adapter. The adapter stores bytes. The domain decides what they mean. A test passes a fake
adapter that keeps the data in memory.

**Where it does not apply.** Do not add a port that has only one implementation and no
test. The interface is then a second name for the same calls. Do not grow the port until it
can express every vendor feature. A wide port pulls the vendor back into the domain.

## Table-driven design

**The problem.** Several cases that differ only by data produce copied code. Each copy has
the same steps and different constants. A new case is a new copy. The copies drift.

**The principle.** When the cases share a procedure, store the differences in a table. Run
one procedure over the row.

**How to apply it.** Write the procedure for one case. Mark the values that change for the
next case. If the control flow stays the same, those values are the row. One row type names
the fields that vary. One array holds a row per case. One function reads a row and applies
it. Adding a case adds a row, not a function. If a case needs a different branch, it is not
the same procedure. Keep that case as code. Example: a table of shipping rates with one row
per country and one function that prices a parcel.

**Where it does not apply.** Do not hide a real branch inside a row of function pointers
when the procedures differ. A table of callbacks is an indirect switch. Use it when the
operations are a closed set that you want to see in one place. Do not use it to avoid
naming a decision.

## Cohesion

**The problem.** A calculation that moves far from the rule it implements gets a second
copy, or it loses a condition that the rule needs. A shell that recomputes every answer
becomes the only file that a change must touch. That shell is not a root. It is a second
copy of every module.

**The principle.** Keep a calculation next to the rule it implements. Pass facts in. Do not
pass the answer back in for the module to calculate again.

**How to apply it.** The root sequences stages. An early stage publishes a model. Later
stages read that model. They do not pack the same fields into a new object with the same
meaning. If you are about to move a formula into the caller, stop. Pass the measurements
instead. A separate reader, such as a display or a log, may read the live object. It is not
inside the sample of the operation, and it does not need the locals of the operation.

**Where it does not apply.** Do not leave a read inside the calculator when the fact comes
from the hidden storage of another layer. That read is a dependency, and the principle of
one-way dependencies applies. Cohesion is about the formula. It is not permission to reach
for globals.

## Idempotency

**The problem.** A retried command that records a transition records it twice. The store
and the log then show two changes when the world changed once. After a crash, a safe retry
becomes a lie.

**The principle.** The same command, with the same inputs, leaves the same stored result.
It does not repeat a side effect that means "a transition happened."

**How to apply it.** The operation compares the requested state with the current state.
When they match, it returns. The write and the transition log sit after that comparison.
Find the side effect that records a change. Put a comparison before it. If the comparison
says that the change is already done, skip the write and skip the log. A query is already
idempotent. A command that appends an event is not, unless the event has a key, so that a
repeat finds the original. Keep a side effect that must run every time, such as a refresh
of a derived cache. Name it so that a reader can tell it from the transition.

**Where it does not apply.** Do not skip a command that must repeat a physical action. A
second "stop" that must cut power again is an actuation, not a record of a transition. Do
not treat the return code of a setter as the state that you compare, unless you have shown
that the code is that state.

## Replace an interface in one step

**The problem.** An old name and a new name for the same operation fork the callers. Each
new call site can pick either name. The old name never dies. A later change updates one
name and leaves the other wrong.

**The principle.** Move every caller to the new interface, and delete the old interface, in
the same change.

**How to apply it.** One read has one name. Add the new name if it does not exist. Change
every caller. Delete the old declaration in that change. Add no wrapper that forwards the
old name to the new name. A wrapper is the fork, kept in the type system. A search for the
old name must find nothing after the change. If a caller cannot move because it needs
different behavior, stop. The two names are not the same operation. Document the
difference, and do not merge them.

**Where it does not apply.** Do not delete a name that outside users still call when you
cannot change those users in the same change. Example: a public library function with
users in other repositories stays until you publish a deprecation. Record that exception as
a break. Inside one repository, one step is the rule.

## Design for test

**The problem.** A decision that reads the clock, the cache, or the store by name can run
only where those things exist. The test then needs the real system. A failure shows up as a
broken system, not as a failed check. Code written so that a test can reach inside and set
private fields tests the wiring of the test, not the decision.

**The principle.** Shape the production code so that a test can supply every fact that the
decision reads, and can see the decision that a caller sees, without the real system.

**How to apply it.** The decision is a function of its arguments and of the state that the
object already holds. Name the decision in one sentence. List the facts that it reads. If
it reads one of them by global name, pass that fact in, or put the outside call behind a
port that the test can replace. The test builds the object, passes the facts, and asserts
the returned command, the mode, or the value that the next stage reads. Assert the result
that a caller observes. Do not assert a private field. Keep the fake at the boundary. Do
not stub a calculation that is the decision itself.

**Where it does not apply.** Do not design a test seam for a write that must hit real
hardware to mean anything. Do not add a flag, a friend declaration, or a test-only method
so that the test can skip a line. If the test needs that, the decision is still hidden. Do
not split a module only to make a test easier when the module has one reason to change.

## Prove the decision without the plant

"The plant" is the real system that the code runs on or controls: a device, a service, or
a live database.

**The problem.** A wiring change can compile and still feed a decision the wrong fact. The
compiler checks types. It does not check that the value in the argument is the value that
the decision read from the source. A test that only builds the program does not check that
either.

**The principle.** Before you move a structure, pin the observable decision. After the
move, the same inputs must produce the same decision.

**How to apply it.** Name the decision in one sentence. Write a test that supplies the
inputs and checks that decision. A test that builds the module, passes the facts and
asserts the decision that a caller can see does not need the real system. Run the test
before the move. Run it after the move. If you cannot run it, say so. Do not report a
compile as a substitute. Keep a short list of the behaviors that still need the real
system. The pin fails when the decision changes. It stays green when you only rename a
local.

**Where it does not apply.** Do not pin a private call order. That test breaks when you
reorder steps that still produce the same decision. Do not add a test for a timing path
that the test environment cannot represent.

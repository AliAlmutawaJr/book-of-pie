@@ first-bite

??? Your own print
The name `__builtin_print` is a mouthful. Give it the name `say`, then use it
to print `Pie is ready!`.
!!!
A function is a value, so it can be given a new name like any other value:

```pie run
say = __builtin_print;
say("Pie is ready!");
```

```output
Pie is ready!
```
???

??? Times tables
Pie has no `*`. Teach it one, using `__builtin_mul`, then print `6 * 7`.
!!!
```pie run
infix * = (a, b) => __builtin_mul(a, b);
__builtin_print(6 * 7);
```

```output
42
```
???

??? Hide and seek
What does this print?

```pie run
__builtin_print("a");   .: __builtin_print("b");
.:: __builtin_print("c"); ::.
__builtin_print("d");
```
!!!
```output
a
d
```

`"b"` is inside a line comment, and `"c"` is inside a block comment.
???

@@ values

??? Three divisions
What does this print?

```pie run+
print(7 / 2);
print(7.0 / 2);
print(7 % 2);
```
!!!
```output
3
3.500000
1
```

Two `Int`s give an `Int`, with the part after the point dropped. One `Double`
makes the answer a `Double`. `%` is the remainder.
???

??? The minus trap
What does this print?

```pie run+
x = 5;
x-1 = 100;
print(x-1);
print(x - 1);
```
!!!
```output
100
4
```

Without spaces, `x-1` is one name, and the second line gives that name the
value `100`. With spaces, `x - 1` is subtraction.
???

??? Strings inside strings
What does this print?

```pie run+
print("{ "{1 + 1}" } pies");
```
!!!
```output
2 pies
```

The inner string `"{1 + 1}"` becomes `"2"`, and then the outer string puts that
in front of `" pies"`.
???

??? The last one
Write an expression that gives the last element of a list `xs`, whatever its
length.
!!!
Positions start at `0`, so the last one is at `length - 1`:

```pie run+
xs = {"apple", "cherry", "pecan"};
print(__builtin_get(xs, __builtin_len(xs) - 1));
```

```output
pecan
```
???

@@ names

??? Inside and out
What does this print?

```pie run+
x = 1;
{
    x = 2;
    x: Int = 4;
};
print(x);
```
!!!
```output
2
```

`x = 2` changes the outer `x`. `x: Int = 4` has a type, so it declares a new
`x` that only lives inside the block.
???

??? Bad maths
What does this print?

```pie run+
1 + 1 = 3;
print(1 + 1);
print(2);
{
    2 = 10;
    print(1 + 1);
    print(2);
};
print(2);
```
!!!
```output
3
2
3
10
2
```

`1 + 1 = 3` only changes the exact expression `1 + 1`, not the number `2`.
Inside the block, `2 = 10` only changes `2`, and only until the block ends.
???

??? Which line stops?

```pie error+
a := 1;
a = 2;
a = "two";
```
!!!
The third line. `:=` gave `a` the type of its first value, `Int`, so `a` can
only hold `Int`s from then on.
???

@@ functions

??? Chained defaults
What does this print?

```pie run+
f = (a, b = a * 2, c = a + b) => print(a, b, c);
f(1);
f(1, c = 0);
f(b = 5, 2);
```
!!!
```output
1 2 3
1 2 0
2 5 7
```

In the last call, `b` is named, so the positional `2` goes to the first
parameter left: `a`. Then `c` is worked out from both.
???

??? Wall check
Which of these calls work, and which stop with an error?

```pie
g = (a; b; c = 0) => a + b + c;
g(1, 2);          .: A
g(1, b = 2);      .: B
g(a = 1, b = 2);  .: C
g(1, 2, 3);       .: D
```
!!!
A and B work, and both give `3`. `a` is before the first wall, so it's
positional-only, and C can't pass it by name. `c` is after the second wall, so
it's keyword-only, and D can't pass it by position.

```pie run+
g = (a; b; c = 0) => a + b + c;
print(g(1, 2), g(1, b = 2), g(1, 2, c = 3));
```

```output
3 3 6
```
???

??? One at a time
What does this print?

```pie run+
add3 = (a, b, c) => a + b + c;
print(add3(1)(2)(3));
print(add3(1, 2)(3));
```
!!!
```output
6
6
```

Each call that's missing arguments gives back a function that waits for the
rest.
???

??? In range
Write `inRange(x, lo, hi)`, which says whether `x` is between `lo` and `hi`.
Make `lo` default to `0` and `hi` default to `10`.
!!!
```pie run+
inRange = (x, lo = 0, hi = 10) => lo <= x and x <= hi;
print(inRange(5));
print(inRange(50));
print(inRange(50, hi = 100));
```

```output
true
false
true
```
???

@@ operators

??? Average
Make `avg` an infix operator, binding like `*`, so that `4 avg 6` is `5`.
What is `1 + 4 avg 6`?
!!!
```pie run+
infix(*) avg = (a, b) => (a + b) / 2;
print(4 avg 6);
print(1 + 4 avg 6);
```

```output
5
6
```

`avg` binds like `*`, so it goes before `+`: `1 + (4 avg 6)`.
???

??? A pushy plus
What does this print?

```pie run+
infix(* +) plus = (a, b) => a + b;
print(2 * 3 plus 4);
print(2 * 3 + 4);
```
!!!
```output
14
10
```

`plus` sits one step *above* `*`, so it goes first: `2 * (3 plus 4)`.
???

??? Backwards day
What does this print?

```pie run
infix + = (a: Int, b: Int) => __builtin_mul(a, b);
infix + = (a: String, b: String) => __builtin_concat(b, a);

__builtin_print(3 + 4);
__builtin_print("pie" + "apple ");
```
!!!
```output
12
apple pie
```

Nothing forces `+` to mean addition. Pie picks the overload by the argument
types.
???

??? The larger one
Write a mixfix operator so that `larger 3 vs 8` gives `8`.
!!!
```pie run+
mixfix(LOW +) larger : vs : = (a, b) => if a > b then a else b;
print(larger 3 vs 8);
```

```output
8
```
???

@@ control-flow

??? FizzBuzz
Print the numbers from 1 to 15, but print `Fizz` for multiples of 3, `Buzz` for
multiples of 5, and `FizzBuzz` for multiples of both.
!!!
```pie run+
loop i : 15 {
    n = i + 1;
    print(
        if n % 15 == 0 then "FizzBuzz"
        else if n % 3 == 0 then "Fizz"
        else if n % 5 == 0 then "Buzz"
        else n
    );
};
```

The loop counts from `0`, so `n` is one more than `i`. Check `15` first:
otherwise `Fizz` would catch it.
???

??? The last round
What does this print?

```pie run+
x = loop i : 5 {
    i * 10;
};
print(x);
```
!!!
```output
40
```

A loop without `break` gives back its last round, and the last round is
`i = 4`.
???

??? Odd squares
Using one comprehension, make the list of squares of the odd numbers below
10.
!!!
```pie run+
print({ loop i : 10, i % 2 == 1 => i * i });
```

```output
{1, 9, 25, 49, 81}
```
???

??? Last in, first out
What does this print?

```pie run+
f = () => {
    __builtin_defer(print("1"));
    print("2");
    __builtin_defer(print("3"));
    print("4");
};
f();
```
!!!
```output
2
4
3
1
```

Deferred code waits for the end of the function, and the last one saved runs
first.
???

@@ classes

??? A stack of plates
Write a `Stack` class with `push`, `pop` and `size` methods. Use a cascade to
push `1`, `2` and `3`, then pop once and print the popped value and the size.
!!!
```pie run+
Stack = class {
    items = {};
    push = (x) => __builtin_push(items, x);
    pop = () => __builtin_pop(items);
    size = () => __builtin_len(items);
};

s = Stack()..push(1)..push(2)..push(3);
print(s.pop(), s.size());
```

```output
3 2
```
???

??? Who has the tea?
What does this print?

```pie run+
Cup = class { tea = 0; };
a = Cup();
b = a;
c = Cup();
b.tea = 5;
print(a.tea, c.tea);
```
!!!
```output
5 0
```

`a` and `b` are the same cup. `c` is a different one.
???

??? Area code
What does this print?

```pie run+
Rect = class {
    w = 3;
    h = w;
    area = w * h;
};
print(Rect().area, Rect(4).area, Rect(4, 2).area);
```
!!!
```output
9 16 8
```

Each starting value uses the members above it, but only runs when nothing was
passed for that member.
???

@@ types

??? Small numbers
Which lines stop with an error?

```pie
Small = union { 1; 2; 3; };
a: Small = 2;      .: A
b: Small = 4;      .: B
c: Small = "2";    .: C
```
!!!
B and C. `Small` only accepts the values `1`, `2` and `3`, and the string `"2"`
isn't the number `2`.
???

??? Only even
Write a concept `Even`, and a function `half` that only accepts even numbers.
!!!
```pie run+
Even = (n: Int) => n % 2 == 0;
half = (n: Even) => n / 2;
print(half(10));
```

```output
5
```

`half(7)` would stop with an error.
???

??? Does it fit?
Which of these work?

```pie
f: (Int) -> Any = (x: Int, y = 2) => x * y;   .: A
g: (Int) -> Any = (x: Int, y) => x;           .: B
h: (Int) -> Any = (x: Any) => x;              .: C
```
!!!
A and C. A's extra parameter has a default, so a call with one argument still
works. B's `y` has no default, so a call with one argument couldn't fill it. C
accepts more than the type asks for, which is fine.
???

@@ unpacking

??? Swap
Swap the values of `a` and `b` in one line, without a third name.
!!!
```pie run+
a = 1;
b = 2;
{a, b} = {b, a};
print(a, b);
```

```output
2 1
```

The right side is built first, from the old values, and then taken apart.
???

??? Ends and middle
What does this print?

```pie run+
{a, ...mid, b} = {1, 2, 3, 4, 5};
print(a + b, mid);
```
!!!
```output
6 2, 3, 4
```
???

??? Who gets what?
What does this print?

```pie run+
Pie = class { flavor = "apple"; slices = 8; price = 12; };
{.price, x, ...rest} = Pie();
print(price, x, rest);
```
!!!
```output
12 apple 8
```

`.price` claims its member first. Then `x` takes the first member left,
`flavor`, and `rest` takes what remains.
???

??? Deep dive
In one unpackment, get the `4` out of `{(1, 2), (3, 4)}`.
!!!
```pie run+
{first, {x, y}} = {(1, 2), (3, 4)};
print(y);
```

```output
4
```
???

@@ matching

??? Sorting hat
What does this print?

```pie run+
f = (x) => match x {
    = 0    => "zero";
    : Int  => "number";
    {a, b} => "pair";
    _      => "something";
};
print(f(0), f(2), f({1, 2}), f("hi"));
```
!!!
```output
zero number pair something
```

Cases are tried from the top, so `0` is caught by `= 0` before it reaches
`: Int`.
???

??? Number words
Write `kind(n)`, which gives `"zero"`, `"negative"`, `"even"` or `"odd"`.
!!!
```pie run+
kind = (n) => match n {
    = 0          => "zero";
    x, x < 0     => "negative";
    x, x % 2 == 0 => "even";
    _            => "odd";
};
print(kind(0), kind(- 3), kind(8), kind(7));
```

```output
zero negative even odd
```
???

??? Counting leaves
Using `Leaf` and `Node` from [Matching recursive shapes](#matching-recursive-shapes),
write `leaves(tree)`, which counts the leaves.
!!!
```pie run+
Leaf = class { value = 0; };
Node = class { left = 0; right = 0; };

leaves = (tree) => match tree {
    : Leaf       => 1;
    {l, r}: Node => leaves(l) + leaves(r);
};
print(leaves(Node(Leaf(1), Node(Leaf(2), Leaf(3)))));
```

```output
3
```
???

@@ enums

??? Traffic light
Make a `Light` enum with `Red`, `Yellow` and `Green`, and a `next` method that
goes Green, Yellow, Red, Green... Add a `name` method, and print the name of
`Light.Red().next()`.
!!!
```pie run+
Light = enum {
    Red, Yellow, Green;

    next = () => match self {
        : Green  => Light.Yellow();
        : Yellow => Light.Red();
        : Red    => Light.Green();
    };
    name = () => match self {
        : Green  => "green";
        : Yellow => "yellow";
        : Red    => "red";
    };
};
print(Light.Red().next().name());
```

```output
green
```
???

??? Heads or tails
What does this print?

```pie run+
Coin = enum { Heads, Tails };
flip = (c: Coin) => match c {
    : Coin.Heads => Coin.Tails();
    _            => Coin.Heads();
};
r = flip(flip(flip(Coin.Heads())));
print(match r { : Coin.Heads => "heads"; _ => "tails"; });
```
!!!
```output
tails
```

Three flips from heads: tails, heads, tails.
???

??? Squares and rectangles
Make a `Shape` enum with `Square { side: Int }` and `Rect { w: Int, h: Int }`,
with an `area` method. Build a rectangle by name.
!!!
```pie run+
Shape = enum {
    Square { side: Int },
    Rect { w: Int, h: Int };

    area = () => match self {
        {s}: Square  => s * s;
        {w, h}: Rect => w * h;
    };
};
print(Shape.Square(3).area());
print(Shape.Rect(h = 2, w = 5).area());
```

```output
9
10
```
???

@@ packs

??? The biggest
Write `biggest(...xs)` with a fold and an operator of your own.
!!!
```pie run+
infix(*) bigger = (a, b) => if a > b then a else b;
biggest = (...xs) => (xs bigger ...);
print(biggest(3, 9, 4));
```

```output
9
```
???

??? Left or right?
What does this print?

```pie run+
left  = (...xs) => (0 - xs - ...);
right = (...xs) => (... - xs - 0);
print(left(1, 2, 3), right(1, 2, 3));
```
!!!
```output
-6 2
```

`left` is `((0 - 1) - 2) - 3`. `right` is `1 - (2 - (3 - 0))`, which is
`1 - (-1)`.
???

??? Shout it
Write `sentence(...words)`, which joins the words with spaces and ends with
`!`.
!!!
```pie run+
sentence = (...words) => (words + ... + " ") + "!";
print(sentence("Pie", "is", "sweet"));
```

```output
Pie is sweet!
```
???

@@ syntax

??? Flip it
Write `flip`, which turns `a - b` into `b - a`. What does `flip(10 - 3)` give
once it's run?
!!!
```pie run+
flip = (`code`) => match code {
    `$a - $b` => `$b - $a`;
};
print(__builtin_eval(flip(10 - 3)));
```

```output
-7
```
???

??? Late answers
What does this print?

```pie run+
code = `x * 2`;
x = 3;
a = __builtin_eval(code);
x * 2 = 100;
b = __builtin_eval(code);
print(a, b);
```
!!!
```output
6 100
```

`x` didn't exist yet when the code was written, so it's looked up when the
code runs. The second time, `x * 2` has been assigned.
???

??? Until
Write an `until : do :` operator that keeps running its body until the
condition is true.
!!!
Both parts need to arrive as code, so they can be run again every round:

```pie run+
mixfix(LOW +) until : do : = (`cond`, `body`) =>
    loop not __builtin_eval(cond) {
        __builtin_eval(body);
    };

n = 0;
until n == 3 do {
    print(n);
    n = n + 1;
};
```

```output
0
1
2
```
???

@@ namespaces

??? Two-way street
What does this print?

```pie run+
space a { x = 1; };
use a::x;
x = 5;
space a { y = x + 1; };
print(a::x, a::y);
```
!!!
```output
5 6
```

`use` made `x` a reference to `a::x`, so `x = 5` changed it. When `a` was
extended, its `x` was already `5`.
???

??? Secret members
What does this print?

```pie run+
space s { 1 + 1 = "two"; };
print(s::{1 + 1}, 1 + 1);
```
!!!
```output
two 2
```

`1 + 1` only means `"two"` inside `s`, or when reached through `s::{...}`.
???

??? A toolbox
Put a word operator `times` in a namespace called `tools`, then use it outside
without writing `tools::`.
!!!
```pie run
space tools {
    infix(*) times = (a, b) => __builtin_mul(a, b);
};
use tools::;
__builtin_print(6 times 7);
```

```output
42
```
???

@@ whole-bakery

??? Ready for pickup
The bakery never uses the `Ready` status. Add a `ready` method to `Order`, and
change the main loop so every order is ready before it's paid. What else in the
program needs to change?
!!!
Add the method next to `pay`:

```pie
ready = () => status = Status.Ready();
```

Then call it in the loop, and print in between to see it:

```pie
loop order : {ali, sam, kim} {
    order.ready();
    print(order);
    order.pay();
    print(order, "-", mood(order.total()));
};
```

Nothing else needs to change: `show` already knows how to describe `Ready`.
???

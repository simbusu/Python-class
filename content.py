"""
Course content: one entry per day, plus the final test.

You can edit this file to change questions or add new ones.
After editing, run:  python validate_content.py
(it checks that every reference solution passes its tests and that
 every "what is the output" question has the right answer).

Quiz question fields
  q        question text
  code     (optional) code shown with the question
  options  list of answer choices
  answer   index of the correct option (0 = first)
  explain  shown to students after the day is closed
  check    True -> validate_content.py runs `code` and checks that its
           output equals options[answer]

Coding problem fields
  id, title, statement (simple markdown: `code`, ```blocks```, - lists)
  starter  code the editor starts with
  solution reference solution (only teachers can see it)
  tests    list of {"in": stdin, "out": expected stdout}
  samples  how many of the first tests are shown to students
"""

def Q(q, options, answer, explain="", code=None, check=False):
    return {"q": q, "options": options, "answer": answer,
            "explain": explain, "code": code, "check": check}

def T(i, o):
    return {"in": i, "out": o}


UNITS = [
# ---------------------------------------------------------------- DAY 1
{
"id": "day1", "day": 1, "title": "Getting Started & Numbers",
"slides": "Deck 1: Introduction, Installation, Python Numbers, Arithmetic operators",
"topics": ["What Python is", "Installing Python 3 and the interpreter",
           "print() and variables", "int, float, complex", "Type conversion",
           "Arithmetic operators: + - * / // % **"],
"quiz_minutes": 15,
"quiz": [
 Q("Python is best described as which kind of language?",
   ["A compiled-only language", "An interpreted, high-level language", "An assembly language", "A markup language"], 1,
   "Python code is run by the interpreter; no separate compile-and-link step is needed."),
 Q("How does Python group statements into a block (for example, the body of an if)?",
   ["With curly braces { }", "With BEGIN and END", "With indentation", "With semicolons"], 2,
   "Statement grouping is done by indentation instead of brackets."),
 Q("What is the output?", ["3.5", "3", "4", "3.0"], 1,
   "// is floor division: the digits after the decimal point are removed.", code="print(7 // 2)", check=True),
 Q("What is the output in Python 3?", ["3", "3.5", "4", "Error"], 1,
   "In Python 3, / always gives a float.", code="print(7 / 2)", check=True),
 Q("What is the output?", ["6", "9", "8", "5"], 2,
   "** is the exponent operator: 2 to the power 3.", code="print(2 ** 3)", check=True),
 Q("What is the output?", ["3", "2", "3.4", "0"], 1,
   "% gives the remainder: 17 = 3*5 + 2.", code="print(17 % 5)", check=True),
 Q("What is the output?", ["<class 'int'>", "<class 'float'>", "<class 'double'>", "<class 'str'>"], 1,
   "A number with a decimal point is a float.", code="print(type(10.5))", check=True),
 Q("Which expression converts the string \"25\" into the integer 25?",
   ["str(25)", "int(\"25\")", "float(\"25\")", "long(\"25\")"], 1,
   "int(x) converts x to an integer. long() does not exist in Python 3."),
 Q("In Python 3, what happened to Python 2's long type?",
   ["It was renamed to bigint", "It was merged into int, which now has unlimited size",
    "It is still used with the L suffix", "It was replaced by float"], 1,
   "Python 3 has just one integer type, int, with unlimited size."),
 Q("What is the output?", ["7.9", "8", "7", "Error"], 2,
   "int() drops the fractional part (it does not round).", code="print(int(7.9))", check=True),
],
"problems": [
 {"id": "p1", "title": "Hello, Python!",
  "statement": "Write a program that prints exactly:\n\n```\nHello, Python!\n```\n\nThis problem has no input.",
  "starter": "# Print the message below this line\n",
  "solution": "print(\"Hello, Python!\")\n",
  "tests": [T("", "Hello, Python!")], "samples": 1},
 {"id": "p2", "title": "Rectangle area and perimeter",
  "statement": "Read the **length** and then the **width** of a rectangle (whole numbers, one per line).\n\n"
               "Print the area and the perimeter in this format:\n\n```\nArea = 20\nPerimeter = 18\n```",
  "starter": "length = int(input())\nwidth = int(input())\n\n# Calculate and print the area and perimeter\n",
  "solution": "length = int(input())\nwidth = int(input())\nprint(\"Area =\", length * width)\nprint(\"Perimeter =\", 2 * (length + width))\n",
  "tests": [T("5\n4\n", "Area = 20\nPerimeter = 18"), T("10\n3\n", "Area = 30\nPerimeter = 26"),
            T("1\n1\n", "Area = 1\nPerimeter = 4"), T("125\n80\n", "Area = 10000\nPerimeter = 410")], "samples": 2},
 {"id": "p3", "title": "Celsius to Fahrenheit",
  "statement": "Read a temperature in Celsius (it may have decimals) and print it in Fahrenheit, "
               "rounded to 2 decimal places with `round(value, 2)`.\n\nFormula: `F = C * 9 / 5 + 32`",
  "starter": "c = float(input())\n\n# Convert to Fahrenheit and print it\n",
  "solution": "c = float(input())\nf = c * 9 / 5 + 32\nprint(round(f, 2))\n",
  "tests": [T("37\n", "98.6"), T("100\n", "212.0"), T("-40\n", "-40.0"), T("36.6\n", "97.88"), T("0\n", "32.0")],
  "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 2
{
"id": "day2", "day": 2, "title": "Strings & Keyboard Input",
"slides": "Deck 1: Python Strings, String operators & methods; Deck 2: Reading from Keyboard",
"topics": ["Creating strings", "Indexing and slicing", "+ and * on strings, in / not in",
           "capitalize(), upper(), isdigit(), count(), len()", "input() always returns a str"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["H", "e", "Hello", "!"], 0, "Indexes start at 0.",
   code="s = 'Hello World!'\nprint(s[0])", check=True),
 Q("What is the output?", ["llo ", "llo", "ell", "lo W"], 1, "s[2:5] gives the characters at index 2, 3 and 4.",
   code="s = 'Hello World!'\nprint(s[2:5])", check=True),
 Q("What is the output?", ["llo World!", "ello World!", "He", "lo World!"], 0, "s[2:] starts at index 2 and goes to the end.",
   code="s = 'Hello World!'\nprint(s[2:])", check=True),
 Q("What is the output?", ["Hi3", "Hi Hi Hi", "HiHiHi", "Error"], 2, "* repeats a string.",
   code="print('Hi' * 3)", check=True),
 Q("What is the output?", ["1", "True", "H", "False"], 1, "in tests membership and gives True or False.",
   code="print('H' in 'Hello')", check=True),
 Q("What does it mean that strings are immutable?",
   ["They cannot be printed", "Their characters cannot be changed in place; you create a new string instead",
    "They can only hold letters", "They are always uppercase"], 1,
   "s[0] = 'J' raises an error. You can only assign a new string to the variable."),
 Q("In Python 3, what type does input() return?",
   ["Whatever type the user types", "int", "str (always)", "It depends on the prompt"], 2,
   "Python 3's input() always returns a string. Use int(input()) to get a number."),
 Q("What is the output?", ["5", "6", "7", "Error"], 1, "len() counts the characters.",
   code="print(len('Python'))", check=True),
 Q("What is the output?", ["PYTHON", "python", "Python", "pYTHON"], 2, "capitalize() makes the first letter uppercase.",
   code="print('python'.capitalize())", check=True),
 Q("What is the output?", ["!", "d", "H", "Error"], 0, "Negative indexes count from the end; -1 is the last character.",
   code="s = 'Hello World!'\nprint(s[-1])", check=True),
],
"problems": [
 {"id": "p1", "title": "Greet the user",
  "statement": "Read a name and print a greeting in this exact format:\n\n```\nHello, Ravi!\n```",
  "starter": "name = input()\n\n# Print the greeting\n",
  "solution": "name = input()\nprint(\"Hello, \" + name + \"!\")\n",
  "tests": [T("Ravi\n", "Hello, Ravi!"), T("Priya\n", "Hello, Priya!"), T("Python Learner\n", "Hello, Python Learner!")],
  "samples": 2},
 {"id": "p2", "title": "Slicing practice",
  "statement": "Read a word (at least 3 letters). Print, each on its own line:\n\n"
               "- the first character\n- the last character\n- the first three characters\n- the word reversed (hint: `word[::-1]`)",
  "starter": "word = input()\n\n",
  "solution": "word = input()\nprint(word[0])\nprint(word[-1])\nprint(word[:3])\nprint(word[::-1])\n",
  "tests": [T("python\n", "p\nn\npyt\nnohtyp"), T("cat\n", "c\nt\ncat\ntac"),
            T("programming\n", "p\ng\npro\ngnimmargorp"), T("level\n", "l\nl\nlev\nlevel")], "samples": 2},
 {"id": "p3", "title": "Shout and count",
  "statement": "Read a sentence. Print it in UPPER CASE, then on the next line print how many times the "
               "lowercase letter `a` appears in the original sentence.\n\nHint: `upper()` and `count()`.",
  "starter": "sentence = input()\n\n",
  "solution": "sentence = input()\nprint(sentence.upper())\nprint(sentence.count('a'))\n",
  "tests": [T("banana bread\n", "BANANA BREAD\n4"), T("hello world\n", "HELLO WORLD\n0"),
            T("A cat and a bat\n", "A CAT AND A BAT\n4"), T("python is fun\n", "PYTHON IS FUN\n0")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 3
{
"id": "day3", "day": 3, "title": "Lists & Tuples",
"slides": "Deck 1: Python Lists, list methods, Python Tuples",
"topics": ["Creating and slicing lists", "append, extend, insert, remove, pop, index, count, sort, reverse",
           "List as stack / queue", "len, max, min, sum", "Tuples: read-only lists, (x,) for one item"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["['abcd', 786]", "[786, 2.23]", "[786, 2.23, 'john']", "[2.23, 'john']"], 1,
   "Slicing [1:3] gives the items at index 1 and 2.",
   code="lst = ['abcd', 786, 2.23, 'john', 70.2]\nprint(lst[1:3])", check=True),
 Q("What is the output?", ["5", "4", "3", "Error"], 1, "append adds ONE item — here the whole list [4, 5].",
   code="a = [1, 2, 3]\na.append([4, 5])\nprint(len(a))", check=True),
 Q("What is the output?", ["4", "5", "3", "2"], 1, "extend adds each item of the given list.",
   code="a = [1, 2, 3]\na.extend([4, 5])\nprint(len(a))", check=True),
 Q("What is the output?", ["[3, 1, 2]", "[1, 2, 3]", "[3, 2, 1]", "None"], 1, "sort() sorts the list in place.",
   code="a = [3, 1, 2]\na.sort()\nprint(a)", check=True),
 Q("What is the output?", ["10 [20, 30]", "30 [10, 20]", "30 [10, 20, 30]", "[10, 20] 30"], 1,
   "pop() with no index removes and returns the last item.",
   code="a = [10, 20, 30]\nx = a.pop()\nprint(x, a)", check=True),
 Q("What is the main difference between a list and a tuple?",
   ["Tuples can hold only numbers", "Lists are immutable, tuples are mutable",
    "Tuples cannot be changed after creation (immutable)", "There is no difference"], 2,
   "Tuples can be thought of as read-only lists."),
 Q("Which of these creates a tuple with exactly one item?", ["(5)", "(5,)", "[5]", "tuple 5"], 1,
   "A single value in parentheses is just that value; the comma makes it a tuple."),
 Q("What is the output?", ["(2, 4)", "(1, 2, 1, 2)", "((1, 2), (1, 2))", "Error"], 1, "* repeats a tuple.",
   code="print((1, 2) * 2)", check=True),
 Q("What is the output?", ["1", "2", "3", "4"], 1, "count(x) returns how many times x appears.",
   code="a = [1, 2, 3, 2]\nprint(a.count(2))", check=True),
 Q("What is the output?", ["['x', 'y', 'w']", "['w', 'x', 'y']", "['x', 'w', 'y']", "Error"], 1,
   "insert(0, x) inserts at the front of the list.",
   code="a = ['x', 'y']\na.insert(0, 'w')\nprint(a)", check=True),
],
"problems": [
 {"id": "p1", "title": "List statistics",
  "statement": "The starter code reads a line of whole numbers into the list `nums`.\n\n"
               "Print, each on its own line: the **largest** number, the **smallest** number, and the **sum** of all numbers.\n\n"
               "Hint: `max()`, `min()`, `sum()`.",
  "starter": "nums = [int(x) for x in input().split()]   # reads the numbers for you\n\n",
  "solution": "nums = [int(x) for x in input().split()]\nprint(max(nums))\nprint(min(nums))\nprint(sum(nums))\n",
  "tests": [T("4 8 15 16 23 42\n", "42\n4\n108"), T("5\n", "5\n5\n5"), T("-3 0 3\n", "3\n-3\n0"),
            T("100 1 50 75\n", "100\n1\n226")], "samples": 2},
 {"id": "p2", "title": "List operations",
  "statement": "The starter code reads a line of words into the list `words`.\n\n"
               "1. Add the word `python` to the **end** of the list.\n"
               "2. Insert the word `first` at the **front** of the list.\n"
               "3. Print the list, then print its length.\n\n"
               "Example: input `a b c` prints\n\n```\n['first', 'a', 'b', 'c', 'python']\n5\n```",
  "starter": "words = input().split()   # reads the words for you\n\n",
  "solution": "words = input().split()\nwords.append('python')\nwords.insert(0, 'first')\nprint(words)\nprint(len(words))\n",
  "tests": [T("a b c\n", "['first', 'a', 'b', 'c', 'python']\n5"), T("hello\n", "['first', 'hello', 'python']\n3"),
            T("red green blue yellow\n", "['first', 'red', 'green', 'blue', 'yellow', 'python']\n6")], "samples": 2},
 {"id": "p3", "title": "Sort and reverse",
  "statement": "The starter code reads a line of whole numbers into `nums`.\n\n"
               "Print the list sorted in ascending order, then on the next line print it in descending order.\n\n"
               "Hint: `sort()` then `reverse()`.",
  "starter": "nums = [int(x) for x in input().split()]   # reads the numbers for you\n\n",
  "solution": "nums = [int(x) for x in input().split()]\nnums.sort()\nprint(nums)\nnums.reverse()\nprint(nums)\n",
  "tests": [T("3 1 2\n", "[1, 2, 3]\n[3, 2, 1]"), T("10 -5 7 7 0\n", "[-5, 0, 7, 7, 10]\n[10, 7, 7, 0, -5]"),
            T("9\n", "[9]\n[9]")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 4
{
"id": "day4", "day": 4, "title": "Sets & Dictionaries",
"slides": "Deck 1: Python Set, Python Dictionary",
"topics": ["set(): no duplicates, membership", "Union |, intersection &, difference -",
           "Dictionaries: key-value pairs", "keys(), values(), items(), get()", "Python 3: items() replaces iteritems()"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["6", "3", "1", "Error"], 1, "A set keeps only unique items: {1, 2, 3}.",
   code="print(len(set([1, 2, 2, 3, 3, 3])))", check=True),
 Q("What is the output?", ["{1, 2, 3, 4}", "{2, 3}", "{1}", "{4}"], 1, "& is intersection: items in both sets.",
   code="a = {1, 2, 3}\nb = {2, 3, 4}\nprint(a & b)", check=True),
 Q("What is the output?", ["[2, 3]", "[1, 2, 3, 4]", "[1, 4]", "[1]"], 1, "| is union: items in either set.",
   code="a = {1, 2, 3}\nb = {2, 3, 4}\nprint(sorted(a | b))", check=True),
 Q("What is the output?", ["[1]", "[4]", "[1, 4]", "[]"], 0, "a - b: items in a that are not in b.",
   code="a = {1, 2, 3}\nb = {2, 3, 4}\nprint(sorted(a - b))", check=True),
 Q("What is the output?", ["code", "john", "6734", "Error"], 2, "d[key] gives the value stored for that key.",
   code="d = {'name': 'john', 'code': 6734}\nprint(d['code'])", check=True),
 Q("In Python 3, which method gives you each key and value together when looping over a dictionary?",
   ["iteritems()", "items()", "pairs()", "keys()"], 1,
   "for k, v in d.items():  — iteritems() was removed in Python 3."),
 Q("What is the output?", ["None", "x", "none", "KeyError"], 2,
   "get() returns the default value when the key is missing (no error).",
   code="d = {}\nprint(d.get('x', 'none'))", check=True),
 Q("Which of these can NOT be used as a dictionary key?", ["A string", "A number", "A tuple", "A list"], 3,
   "Keys must be immutable; lists can change, so they cannot be keys."),
 Q("What is the output?", ["1", "2", "3", "Error"], 1, "Assigning to a new key adds it.",
   code="d = {'a': 1}\nd['b'] = 2\nprint(len(d))", check=True),
 Q("How do you create an EMPTY set?", ["{}", "set()", "[]", "()"], 1,
   "{} creates an empty dictionary, not a set."),
],
"problems": [
 {"id": "p1", "title": "Student record",
  "statement": "Read a student's **name**, **age** (whole number) and **city**, one per line.\n\n"
               "Create a dictionary with the keys `name`, `age` and `city` (in that order; store age as an int) and print it. "
               "Then print the list of its keys.\n\nExample output:\n\n"
               "```\n{'name': 'Ravi', 'age': 20, 'city': 'Chennai'}\n['name', 'age', 'city']\n```",
  "starter": "name = input()\nage = int(input())\ncity = input()\n\n",
  "solution": "name = input()\nage = int(input())\ncity = input()\nstudent = {'name': name, 'age': age, 'city': city}\nprint(student)\nprint(list(student.keys()))\n",
  "tests": [T("Ravi\n20\nChennai\n", "{'name': 'Ravi', 'age': 20, 'city': 'Chennai'}\n['name', 'age', 'city']"),
            T("Priya\n19\nBengaluru\n", "{'name': 'Priya', 'age': 19, 'city': 'Bengaluru'}\n['name', 'age', 'city']"),
            T("Arun\n22\nMadurai\n", "{'name': 'Arun', 'age': 22, 'city': 'Madurai'}\n['name', 'age', 'city']")], "samples": 1},
 {"id": "p2", "title": "Marks lookup",
  "statement": "The starter code has a dictionary `marks`. Read a student name and print that student's marks. "
               "If the name is not in the dictionary, print `Not found`.\n\nHint: `marks.get(name, 'Not found')`.",
  "starter": "marks = {'ravi': 85, 'priya': 92, 'arun': 78, 'meena': 66}\nname = input()\n\n",
  "solution": "marks = {'ravi': 85, 'priya': 92, 'arun': 78, 'meena': 66}\nname = input()\nprint(marks.get(name, 'Not found'))\n",
  "tests": [T("priya\n", "92"), T("john\n", "Not found"), T("ravi\n", "85"), T("meena\n", "66"), T("Ravi\n", "Not found")],
  "samples": 2},
 {"id": "p3", "title": "Set operations",
  "statement": "Read two lines of whole numbers (the starter code turns them into sets `a` and `b`).\n\n"
               "Print, each as a **sorted list** on its own line:\n\n"
               "- the union of a and b\n- the intersection of a and b\n- the numbers in a but not in b\n\n"
               "Hint: `sorted(a | b)`",
  "starter": "a = set(int(x) for x in input().split())\nb = set(int(x) for x in input().split())\n\n",
  "solution": "a = set(int(x) for x in input().split())\nb = set(int(x) for x in input().split())\nprint(sorted(a | b))\nprint(sorted(a & b))\nprint(sorted(a - b))\n",
  "tests": [T("1 2 3\n2 3 4\n", "[1, 2, 3, 4]\n[2, 3]\n[1]"), T("5 5 6\n7 8\n", "[5, 6, 7, 8]\n[]\n[5, 6]"),
            T("10 20 30\n10 20 30\n", "[10, 20, 30]\n[10, 20, 30]\n[]")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 5
{
"id": "day5", "day": 5, "title": "Operators & Decisions",
"slides": "Deck 1: Basic Operators (comparison, logical, bitwise, assignment), IF / ELSE / elif",
"topics": ["Comparison operators", "and, or, not", "Bitwise & | ^ ~ << >>", "Assignment operators += -= *= ...",
           "if, elif, else", "Indentation defines the block"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["False", "True", "Error", "10"], 1, "== compares values; 10 and 10.0 are equal.",
   code="print(10 == 10.0)", check=True),
 Q("What is the output?", ["True", "False", "None", "Error"], 1, "and is True only if both sides are True.",
   code="print(5 > 3 and 2 > 4)", check=True),
 Q("What is the output?", ["True", "False", "not True", "Error"], 1, "not reverses the logical state.",
   code="print(not (5 > 3))", check=True),
 Q("What is the output?", ["12", "61", "49", "73"], 0, "60 = 0011 1100, 13 = 0000 1101, AND = 0000 1100 = 12.",
   code="a = 60\nb = 13\nprint(a & b)", check=True),
 Q("What is the output?", ["12", "61", "49", "-61"], 1, "OR keeps a bit if it is set in either operand: 0011 1101 = 61.",
   code="print(60 | 13)", check=True),
 Q("What is the output?", ["7", "10", "20", "1"], 2, "<< 2 shifts left by 2 bits, i.e. multiplies by 4.",
   code="print(5 << 2)", check=True),
 Q("What is the output?", ["20", "25", "30", "15"], 2, "x becomes 15, then 15 * 2 = 30.",
   code="x = 10\nx += 5\nx *= 2\nprint(x)", check=True),
 Q("What is the output?", ["A", "B", "C", "B\nC"], 1, "Only the first true branch runs: 15 > 10.",
   code="x = 15\nif x > 20:\n    print(\"A\")\nelif x > 10:\n    print(\"B\")\nelse:\n    print(\"C\")", check=True),
 Q("Which keyword checks another condition when the first if condition is false?", ["else if", "elif", "elseif", "then"], 1,
   "You can have any number of elif parts but at most one else."),
 Q("What is the output?", ["0", "True", "hello", "False"], 2,
   "Outside a decision, or returns the first true value (0 is false, so it returns 'hello').",
   code="print(0 or \"hello\")", check=True),
],
"problems": [
 {"id": "p1", "title": "Even or odd",
  "statement": "Read a whole number. Print `Even` if it is even, otherwise print `Odd`.",
  "starter": "n = int(input())\n\n",
  "solution": "n = int(input())\nif n % 2 == 0:\n    print(\"Even\")\nelse:\n    print(\"Odd\")\n",
  "tests": [T("4\n", "Even"), T("7\n", "Odd"), T("0\n", "Even"), T("-3\n", "Odd"), T("1000001\n", "Odd")], "samples": 2},
 {"id": "p2", "title": "Grade calculator",
  "statement": "Read marks (0 to 100) and print the grade:\n\n"
               "- `A` for 90 and above\n- `B` for 75 to 89\n- `C` for 50 to 74\n- `F` below 50",
  "starter": "marks = int(input())\n\n",
  "solution": "marks = int(input())\nif marks >= 90:\n    print(\"A\")\nelif marks >= 75:\n    print(\"B\")\nelif marks >= 50:\n    print(\"C\")\nelse:\n    print(\"F\")\n",
  "tests": [T("95\n", "A"), T("75\n", "B"), T("49\n", "F"), T("90\n", "A"), T("74\n", "C"), T("50\n", "C"), T("0\n", "F")],
  "samples": 3},
 {"id": "p3", "title": "Leap year",
  "statement": "Read a year and print `Leap year` or `Not a leap year`.\n\n"
               "A year is a leap year if it is divisible by 4 **and** not divisible by 100, **or** if it is divisible by 400.",
  "starter": "year = int(input())\n\n",
  "solution": "year = int(input())\nif (year % 4 == 0 and year % 100 != 0) or year % 400 == 0:\n    print(\"Leap year\")\nelse:\n    print(\"Not a leap year\")\n",
  "tests": [T("2024\n", "Leap year"), T("1900\n", "Not a leap year"), T("2000\n", "Leap year"),
            T("2023\n", "Not a leap year"), T("2100\n", "Not a leap year")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 6
{
"id": "day6", "day": 6, "title": "Loops",
"slides": "Deck 1: While, FOR, else with loops, Break / Continue / pass",
"topics": ["while loops", "for loops and range()", "break and continue", "else on a loop", "pass"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["1 2 3", "0 1 2", "0 1 2 3", "1 2"], 1, "range(3) gives 0, 1, 2.",
   code="for i in range(3):\n    print(i, end=' ')", check=True),
 Q("What is the output?", ["[2, 5, 8]", "[2, 5, 8, 11]", "[3, 6, 9]", "[2, 3, 4]"], 0,
   "range(start, stop, step): starts at 2, adds 3, stops before 10.",
   code="print(list(range(2, 10, 3)))", check=True),
 Q("What is the output?", ["4", "5", "6", "Infinite loop"], 2, "i goes 0, 2, 4, 6; the loop stops when i < 5 is false.",
   code="i = 0\nwhile i < 5:\n    i += 2\nprint(i)", check=True),
 Q("What is the output?", ["0\n1\n2", "0\n1\n2\n3", "3", "1\n2\n3"], 0, "break leaves the loop as soon as i is 3.",
   code="for i in range(10):\n    if i == 3:\n        break\n    print(i)", check=True),
 Q("What is the output?", ["0\n2\n4", "1\n3", "1\n2\n3\n4", "0\n1"], 1, "continue skips the rest of the loop body for even numbers.",
   code="for i in range(5):\n    if i % 2 == 0:\n        continue\n    print(i)", check=True),
 Q("What is the output?", ["Nothing", "done", "0\n1\n2\ndone", "Error"], 1,
   "The else part of a loop runs when the loop finishes normally.",
   code="for i in range(3):\n    pass\nelse:\n    print(\"done\")", check=True),
 Q("When is the else block of a for loop NOT executed?",
   ["When the list is empty", "When the loop ends because of break", "When continue is used", "It always runs"], 1,
   "else runs when the loop is exhausted, but not when you break out of it."),
 Q("What does the pass statement do?", ["Exits the program", "Skips to the next loop iteration",
   "Nothing — it is a placeholder where a statement is required", "Ends the loop"], 2,
   "pass is a null operation, useful in stubs."),
 Q("What is the output?", ["abc", "ABC", "A B C", "A\nB\nC"], 1, "end=\"\" prints without a newline.",
   code="for ch in \"abc\":\n    print(ch.upper(), end=\"\")", check=True),
 Q("What is the output?", ["4", "10", "1234", "24"], 1, "The loop adds 1 + 2 + 3 + 4.",
   code="total = 0\nfor n in [1, 2, 3, 4]:\n    total += n\nprint(total)", check=True),
],
"problems": [
 {"id": "p1", "title": "Multiplication table",
  "statement": "Read a number `n` and print its multiplication table from 1 to 10 in this format:\n\n"
               "```\n5 x 1 = 5\n5 x 2 = 10\n...\n5 x 10 = 50\n```",
  "starter": "n = int(input())\n\n",
  "solution": "n = int(input())\nfor i in range(1, 11):\n    print(n, \"x\", i, \"=\", n * i)\n",
  "tests": [T("5\n", "\n".join(f"5 x {i} = {5*i}" for i in range(1, 11))),
            T("12\n", "\n".join(f"12 x {i} = {12*i}" for i in range(1, 11))),
            T("1\n", "\n".join(f"1 x {i} = {i}" for i in range(1, 11)))], "samples": 1},
 {"id": "p2", "title": "Sum of digits",
  "statement": "Read a non-negative whole number and print the sum of its digits.\n\n"
               "Example: `4096` gives `19` (4 + 0 + 9 + 6).\n\nTry it with a `while` loop using `% 10` and `// 10`.",
  "starter": "n = int(input())\n\n",
  "solution": "n = int(input())\ntotal = 0\nwhile n > 0:\n    total += n % 10\n    n //= 10\nprint(total)\n",
  "tests": [T("4096\n", "19"), T("7\n", "7"), T("0\n", "0"), T("99999\n", "45"), T("1000000001\n", "2")], "samples": 2},
 {"id": "p3", "title": "Prime check",
  "statement": "Read a whole number `n` (n ≥ 1). Print `Prime` if it is a prime number, otherwise print `Not prime`.\n\n"
               "Remember: 1 is not prime. Hint: use `break` and the loop's `else`.",
  "starter": "n = int(input())\n\n",
  "solution": "n = int(input())\nif n < 2:\n    print(\"Not prime\")\nelse:\n    for i in range(2, n):\n        if n % i == 0:\n            print(\"Not prime\")\n            break\n    else:\n        print(\"Prime\")\n",
  "tests": [T("7\n", "Prime"), T("10\n", "Not prime"), T("1\n", "Not prime"), T("2\n", "Prime"),
            T("97\n", "Prime"), T("91\n", "Not prime")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 7
{
"id": "day7", "day": 7, "title": "Functions",
"slides": "Deck 1: Defining Functions, default & keyword arguments, docstrings, PEP 8, map/filter/reduce, list comprehension",
"topics": ["def and return", "Default argument values", "Keyword arguments", "Docstrings and PEP 8",
           "map(), filter(), reduce() (from functools)", "List comprehensions"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["0", "None", "pass", "Error"], 1, "A function that does not return a value returns None.",
   code="def f():\n    pass\n\nprint(f())", check=True),
 Q("What is the output?", ["3", "8", "5", "Error"], 1, "b uses its default value 5.",
   code="def add(a, b=5):\n    return a + b\n\nprint(add(3))", check=True),
 Q("Given def parrot(voltage, state='a stiff', action='voom'), which call is INVALID?",
   ["parrot(1000)", "parrot(action='VOOOOOM', voltage=1000000)",
    "parrot(voltage=5.0, 'dead')", "parrot('a thousand', state='pushing up the daisies')"], 2,
   "A positional (non-keyword) argument cannot come after a keyword argument."),
 Q("What is the output?", ["[2]", "[1, 2]", "[1]\n[2]", "Error"], 1,
   "The default list is created only once, so it keeps items between calls.",
   code="def f(x, L=[]):\n    L.append(x)\n    return L\n\nf(1)\nprint(f(2))", check=True),
 Q("What is the output?", ["[1, 2, 3]", "[2, 4, 6]", "<map object>", "12"], 1,
   "map() calls the function on every item; list() collects the results.",
   code="print(list(map(lambda x: x * 2, [1, 2, 3])))", check=True),
 Q("What is the output?", ["[1, 2]", "[3, 4]", "[True, True]", "[2, 3, 4]"], 1, "filter() keeps the items for which the function is true.",
   code="print(list(filter(lambda x: x > 2, [1, 2, 3, 4])))", check=True),
 Q("What is the output?", ["[1, 3, 6, 10]", "10", "24", "Error: reduce is not defined"], 1,
   "reduce() combines items: ((1+2)+3)+4. In Python 3 it must be imported from functools.",
   code="from functools import reduce\nprint(reduce(lambda a, b: a + b, [1, 2, 3, 4]))", check=True),
 Q("What is the output?", ["[6, 12, 18]", "[8, 64, 216]", "[2, 4, 6]", "[4, 16, 36]"], 1, "x**3 cubes each value.",
   code="vec = [2, 4, 6]\nprint([x**3 for x in vec])", check=True),
 Q("PEP 8 recommends indenting code with:", ["1 tab", "2 spaces", "4 spaces", "8 spaces"], 2,
   "Use 4-space indentation and no tabs."),
 Q("How do you read a function's documentation string?", ["f.doc()", "f.__doc__", "help.f", "f.docstring"], 1,
   "The first string in the function body is stored in __doc__."),
],
"problems": [
 {"id": "p1", "title": "Factorial function",
  "statement": "Complete the function `factorial(n)` so that it **returns** n! (n factorial).\n\n"
               "`0! = 1`, `5! = 5 x 4 x 3 x 2 x 1 = 120`.\n\nThe code at the bottom reads `n` and prints the result — don't change it.",
  "starter": "def factorial(n):\n    # write your code here\n    pass\n\n\nn = int(input())\nprint(factorial(n))\n",
  "solution": "def factorial(n):\n    result = 1\n    for i in range(2, n + 1):\n        result *= i\n    return result\n\n\nn = int(input())\nprint(factorial(n))\n",
  "tests": [T("5\n", "120"), T("0\n", "1"), T("1\n", "1"), T("10\n", "3628800"), T("20\n", "2432902008176640000")], "samples": 2},
 {"id": "p2", "title": "Greeting with a default argument",
  "statement": "Write a function `greet(name, greeting=\"Hello\")` that **returns** the string `greeting, name!`.\n\n"
               "The code at the bottom reads a name and a greeting. If the greeting line is empty it calls `greet(name)` "
               "so your default value is used.\n\nExamples: `greet('Ravi')` → `Hello, Ravi!`, `greet('Ravi', 'Vanakkam')` → `Vanakkam, Ravi!`",
  "starter": "def greet(name, greeting=\"Hello\"):\n    # return the greeting string\n    pass\n\n\nname = input()\ng = input()\nif g:\n    print(greet(name, g))\nelse:\n    print(greet(name))\n",
  "solution": "def greet(name, greeting=\"Hello\"):\n    return greeting + \", \" + name + \"!\"\n\n\nname = input()\ng = input()\nif g:\n    print(greet(name, g))\nelse:\n    print(greet(name))\n",
  "tests": [T("Ravi\n\n", "Hello, Ravi!"), T("Ravi\nVanakkam\n", "Vanakkam, Ravi!"), T("Priya\nGood morning\n", "Good morning, Priya!"),
            T("Arun\n\n", "Hello, Arun!")], "samples": 2},
 {"id": "p3", "title": "Squares of even numbers",
  "statement": "The starter code reads a line of whole numbers into `nums`.\n\n"
               "Using a **list comprehension**, build a list of the squares of the even numbers (in the same order) and print it.\n\n"
               "Example: `1 2 3 4 5 6` → `[4, 16, 36]`",
  "starter": "nums = [int(x) for x in input().split()]\n\n",
  "solution": "nums = [int(x) for x in input().split()]\nprint([x * x for x in nums if x % 2 == 0])\n",
  "tests": [T("1 2 3 4 5 6\n", "[4, 16, 36]"), T("1 3 5\n", "[]"), T("10 -2 7\n", "[100, 4]"), T("0\n", "[0]")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 8
{
"id": "day8", "day": 8, "title": "Modules, Output Formatting & Files",
"slides": "Deck 2: Modules, Packages, Input and Output, File I/O",
"topics": ["import, from ... import", "__name__ == \"__main__\"", "Standard modules: math, sys, os",
           "str.format(), % formatting, f-strings", "open(), read(), readline(), write(), with",
           "os.rename(), os.remove()"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["4", "4.0", "16", "Error"], 1, "math.sqrt() returns a float.",
   code="import math\nprint(math.sqrt(16))", check=True),
 Q("After the line  from math import pi  how do you use pi?", ["math.pi", "pi", "math->pi", "import.pi"], 1,
   "from ... import puts the name directly into your program."),
 Q("When you run a file directly (python myfile.py), what is the value of __name__ inside it?",
   ["\"myfile\"", "\"__main__\"", "\"main\"", "None"], 1,
   "That is why  if __name__ == \"__main__\":  only runs when the file is executed as a script."),
 Q("What is the output?", ["{0} and {1}", "spam and eggs", "eggs and spam", "Error"], 1,
   "The numbers refer to the position of the arguments given to format().",
   code="print('{0} and {1}'.format('spam', 'eggs'))", check=True),
 Q("What is the output?", ["3.14159", "3.142", "3.14", "  3.1"], 1, "%5.3f: 3 digits after the decimal point.",
   code="print('%5.3f' % 3.14159)", check=True),
 Q("What is the output?", ["Hi {name}", "Hi Ravi", "Hi name", "Error"], 1, "An f-string puts the value of the variable inside { }.",
   code="name = 'Ravi'\nprint(f\"Hi {name}\")", check=True),
 Q("Which mode opens a file to add text at the END without deleting what is already there?", ["'r'", "'w'", "'a'", "'x+'"], 2,
   "'w' overwrites an existing file; 'a' appends."),
 Q("Which statement makes sure a file is closed automatically, even if an error happens?", ["try", "with", "close", "finally only"], 1,
   "with open('f.txt') as f: ... closes the file when the block ends."),
 Q("What does f.readline() return when the end of the file has been reached?", ["None", "'\\n'", "'' (an empty string)", "It raises EOFError"], 2,
   "A blank line is '\\n', so an empty string clearly means end of file."),
 Q("Which function deletes a file in Python?", ["os.delete()", "os.remove()", "file.delete()", "del file"], 1,
   "os.remove('test2.txt') deletes the file (there is no os.delete)."),
],
"problems": [
 {"id": "p1", "title": "Circle area with math",
  "statement": "Read the radius of a circle (it may have decimals). Using the `math` module, print:\n\n"
               "- the area `math.pi * r * r` rounded to 2 decimal places (`round(area, 2)`)\n"
               "- on the next line, `math.ceil()` of the area",
  "starter": "import math\n\nr = float(input())\n\n",
  "solution": "import math\n\nr = float(input())\narea = math.pi * r * r\nprint(round(area, 2))\nprint(math.ceil(area))\n",
  "tests": [T("1\n", "3.14\n4"), T("2.5\n", "19.63\n20"), T("10\n", "314.16\n315"), T("0.5\n", "0.79\n1")], "samples": 2},
 {"id": "p2", "title": "Formatted bill line",
  "statement": "Read an item name, a quantity (whole number) and a unit price (may have decimals), one per line.\n\n"
               "Print one line in this format, with the total shown with **2 decimal places**:\n\n"
               "```\nPen x 3 = 30.00\n```\n\nHint: `f\"{total:.2f}\"` or `'{:.2f}'.format(total)`",
  "starter": "item = input()\nqty = int(input())\nprice = float(input())\n\n",
  "solution": "item = input()\nqty = int(input())\nprice = float(input())\ntotal = qty * price\nprint(f\"{item} x {qty} = {total:.2f}\")\n",
  "tests": [T("Pen\n3\n10\n", "Pen x 3 = 30.00"), T("Notebook\n2\n45.5\n", "Notebook x 2 = 91.00"),
            T("Eraser\n7\n2.25\n", "Eraser x 7 = 15.75")], "samples": 2},
 {"id": "p3", "title": "Write and read a file",
  "statement": "The first input line is a number `n`, followed by `n` lines of text.\n\n"
               "1. Write the `n` lines to a file called `notes.txt` (one per line).\n"
               "2. Open `notes.txt` again, read it back, and print each line with its line number:\n\n"
               "```\n1: first line\n2: second line\n```\n\nUse `with open(...)` for both steps.",
  "starter": "n = int(input())\nlines = []\nfor i in range(n):\n    lines.append(input())\n\n# 1. write the lines to notes.txt\n\n# 2. read notes.txt back and print the numbered lines\n",
  "solution": "n = int(input())\nlines = []\nfor i in range(n):\n    lines.append(input())\n\nwith open('notes.txt', 'w') as f:\n    for line in lines:\n        f.write(line + '\\n')\n\nwith open('notes.txt') as f:\n    number = 1\n    for line in f:\n        print(str(number) + ': ' + line.rstrip('\\n'))\n        number += 1\n",
  "tests": [T("2\nfirst line\nsecond line\n", "1: first line\n2: second line"),
            T("3\nPython\nis\nfun\n", "1: Python\n2: is\n3: fun"), T("1\nhello world\n", "1: hello world")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 9
{
"id": "day9", "day": 9, "title": "Exceptions & Classes",
"slides": "Deck 2: Errors and Exceptions; Deck 3: OOP terminology, Creating Classes, instances, attributes",
"topics": ["Syntax errors vs exceptions", "try / except / else / finally", "Catching several exceptions",
           "raise", "class, __init__ and self", "Class variables vs instance variables",
           "getattr, hasattr, setattr, delattr"],
"quiz_minutes": 15,
"quiz": [
 Q("What is the output?", ["0", "error", "ZeroDivisionError", "Nothing"], 1, "The except block handles the ZeroDivisionError.",
   code="try:\n    print(1 / 0)\nexcept ZeroDivisionError:\n    print(\"error\")", check=True),
 Q("Which exception does int(\"abc\") raise?", ["TypeError", "ValueError", "NameError", "SyntaxError"], 1,
   "The type (str) is fine but the value cannot be converted."),
 Q("In try / except / else, when does the else block run?", ["Always", "Only when an exception happened",
   "Only when NO exception happened in the try block", "Never"], 2,
   "else is for code that should run only if the try block succeeded."),
 Q("What is the output?", ["ok", "bad\nend", "ok\nend", "end"], 2, "No exception, so else runs; finally always runs.",
   code="try:\n    x = int(\"5\")\nexcept ValueError:\n    print(\"bad\")\nelse:\n    print(\"ok\")\nfinally:\n    print(\"end\")", check=True),
 Q("When does a finally block run?", ["Only if there is no exception", "Only if there is an exception", "Always, before leaving the try statement", "Only with break"], 2,
   "finally is for clean-up actions that must happen in all cases."),
 Q("Which line causes a SyntaxError (not an exception at run time)?",
   ["print(10 * (1/0))", "while True print('Hello world')", "int('abc')", "[1, 2][5]"], 1,
   "The colon after while True is missing, so the parser cannot read the line."),
 Q("By convention, what is the first parameter of every method in a class called?", ["this", "self", "me", "cls_obj"], 1,
   "Python passes the object automatically as the first argument."),
 Q("What is __init__ in a class?", ["A destructor", "The constructor / initialization method called when an object is created",
   "A class variable", "A module"], 1, "Employee(\"Zara\", 2000) calls __init__ with those arguments."),
 Q("What is the output?", ["0", "1", "2", "Error"], 2, "empCount is a class variable shared by all objects; it was increased twice.",
   code="class Employee:\n    empCount = 0\n    def __init__(self, name):\n        self.name = name\n        Employee.empCount += 1\n\ne1 = Employee(\"Zara\")\ne2 = Employee(\"Manni\")\nprint(Employee.empCount)", check=True),
 Q("What is the output?", ["True", "False", "age", "Error"], 1, "After del, the object no longer has the 'age' attribute.",
   code="class P:\n    pass\n\np = P()\np.age = 8\ndel p.age\nprint(hasattr(p, 'age'))", check=True),
],
"problems": [
 {"id": "p1", "title": "Safe division",
  "statement": "Read two lines `a` and `b` and convert both to integers. Print `a / b` rounded to 2 decimal places.\n\n"
               "- If `b` is 0, print `Cannot divide by zero`\n- If either value is not a whole number, print `Invalid input`\n\n"
               "Use `try` / `except ValueError` / `except ZeroDivisionError`.",
  "starter": "a = input()\nb = input()\n\n",
  "solution": "a = input()\nb = input()\ntry:\n    result = int(a) / int(b)\n    print(round(result, 2))\nexcept ValueError:\n    print(\"Invalid input\")\nexcept ZeroDivisionError:\n    print(\"Cannot divide by zero\")\n",
  "tests": [T("10\n4\n", "2.5"), T("5\n0\n", "Cannot divide by zero"), T("ten\n2\n", "Invalid input"),
            T("7\n3\n", "2.33"), T("8\nx\n", "Invalid input"), T("-9\n3\n", "-3.0")], "samples": 3},
 {"id": "p2", "title": "Keep asking for a number",
  "statement": "Keep reading lines until a line contains a valid whole number.\n\n"
               "For every invalid line print `Invalid: <line>`. When a valid number arrives print `Got <number>` and stop.\n\n"
               "Example input:\n\n```\nabc\n4.5\n12\n```\n\nOutput:\n\n```\nInvalid: abc\nInvalid: 4.5\nGot 12\n```\n\n"
               "Hint: `while True:` with `try` / `except ValueError` and `break`.",
  "starter": "while True:\n    line = input()\n    # try to convert line with int(...)\n",
  "solution": "while True:\n    line = input()\n    try:\n        n = int(line)\n        print(\"Got\", n)\n        break\n    except ValueError:\n        print(\"Invalid:\", line)\n",
  "tests": [T("abc\n4.5\n12\n", "Invalid: abc\nInvalid: 4.5\nGot 12"), T("7\n", "Got 7"),
            T("x\ny\nz\n-3\n99\n", "Invalid: x\nInvalid: y\nInvalid: z\nGot -3")], "samples": 2},
 {"id": "p3", "title": "BankAccount class",
  "statement": "Complete the class `BankAccount`:\n\n"
               "- `__init__(self, balance)` stores the starting balance\n"
               "- `deposit(self, amount)` adds to the balance\n"
               "- `withdraw(self, amount)` subtracts from the balance, but if `amount` is more than the balance it prints `Insufficient funds` and changes nothing\n"
               "- `get_balance(self)` returns the balance\n\n"
               "The code at the bottom reads the starting balance and commands like `deposit 100`, `withdraw 30`, ending with `end`. Don't change it.",
  "starter": "class BankAccount:\n    def __init__(self, balance):\n        pass\n\n    def deposit(self, amount):\n        pass\n\n    def withdraw(self, amount):\n        pass\n\n    def get_balance(self):\n        pass\n\n\nacc = BankAccount(int(input()))\nwhile True:\n    parts = input().split()\n    if parts[0] == \"end\":\n        break\n    if parts[0] == \"deposit\":\n        acc.deposit(int(parts[1]))\n    elif parts[0] == \"withdraw\":\n        acc.withdraw(int(parts[1]))\nprint(\"Balance:\", acc.get_balance())\n",
  "solution": "class BankAccount:\n    def __init__(self, balance):\n        self.balance = balance\n\n    def deposit(self, amount):\n        self.balance += amount\n\n    def withdraw(self, amount):\n        if amount > self.balance:\n            print(\"Insufficient funds\")\n        else:\n            self.balance -= amount\n\n    def get_balance(self):\n        return self.balance\n\n\nacc = BankAccount(int(input()))\nwhile True:\n    parts = input().split()\n    if parts[0] == \"end\":\n        break\n    if parts[0] == \"deposit\":\n        acc.deposit(int(parts[1]))\n    elif parts[0] == \"withdraw\":\n        acc.withdraw(int(parts[1]))\nprint(\"Balance:\", acc.get_balance())\n",
  "tests": [T("100\ndeposit 50\nwithdraw 30\nend\n", "Balance: 120"),
            T("50\nwithdraw 80\ndeposit 10\nend\n", "Insufficient funds\nBalance: 60"),
            T("0\nend\n", "Balance: 0"),
            T("1000\nwithdraw 1000\nwithdraw 1\ndeposit 5\nwithdraw 5\nend\n", "Insufficient funds\nBalance: 0")], "samples": 2},
],
},
# ---------------------------------------------------------------- DAY 10
{
"id": "day10", "day": 10, "title": "Inheritance & More OOP",
"slides": "Deck 3: Inheritance, Multiple Inheritance, Overriding, Operator Overloading, Data Hiding, Standard Modules",
"topics": ["class Child(Parent):", "Overriding methods and super()", "Multiple inheritance",
           "issubclass() and isinstance()", "Operator overloading with __add__ and __str__",
           "Data hiding with __name (name mangling)", "__del__ and garbage collection"],
"quiz_minutes": 15,
"quiz": [
 Q("In  class B(A):  what is B?", ["The parent of A", "A subclass (child) of A", "An instance of A", "A module"], 1,
   "The parent class is listed in parentheses after the new class name."),
 Q("What is the output?", ["True", "False", "B", "Error"], 0, "issubclass(sub, sup) is True when sub derives from sup.",
   code="class A:\n    pass\n\nclass B(A):\n    pass\n\nprint(issubclass(B, A))", check=True),
 Q("What is the output?", ["True", "False", "None", "Error"], 0,
   "isinstance is also True for an instance of a subclass.",
   code="class A:\n    pass\n\nclass B(A):\n    pass\n\nprint(isinstance(B(), A))", check=True),
 Q("What is the output?", ["Parent", "Child", "Parent\nChild", "Error"], 1, "The child's method overrides the parent's.",
   code="class Parent:\n    def speak(self):\n        print(\"Parent\")\n\nclass Child(Parent):\n    def speak(self):\n        print(\"Child\")\n\nChild().speak()", check=True),
 Q("What is the output?", ["Child", "Parent\nChild", "Child\nParent", "Parent"], 1, "super().speak() calls the parent's version first.",
   code="class Parent:\n    def speak(self):\n        print(\"Parent\")\n\nclass Child(Parent):\n    def speak(self):\n        super().speak()\n        print(\"Child\")\n\nChild().speak()", check=True),
 Q("Which special method lets you use the + operator with your own objects?", ["__plus__", "__add__", "__sum__", "__init__"], 1,
   "Defining __add__ is operator overloading."),
 Q("A class Secret has an attribute named __code. How can it still be reached from outside?",
   ["obj.__code", "obj._Secret__code", "obj.code", "It can never be reached"], 1,
   "Python changes the name to include the class name (name mangling)."),
 Q("What is the output?", ["<__main__.Point object>", "Point(1, 2)", "1 2", "Error"], 1, "print() uses the __str__ method.",
   code="class Point:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n    def __str__(self):\n        return f\"Point({self.x}, {self.y})\"\n\nprint(Point(1, 2))", check=True),
 Q("Which is the correct way to inherit from two classes A and B?", ["class C(A + B):", "class C(A, B):", "class C(A)(B):", "class C extends A, B:"], 1,
   "List all the base classes, separated by commas."),
 Q("Which special method is the destructor, called when an object is about to be destroyed?", ["__init__", "__end__", "__del__", "__exit__"], 2,
   "__del__ runs when the object's reference count reaches zero."),
],
"problems": [
 {"id": "p1", "title": "Shapes with inheritance",
  "statement": "Complete the classes so that `Rectangle` and `Circle` both **inherit** from `Shape` and **override** `area()`:\n\n"
               "- `Rectangle(w, h)` → area `w * h`\n- `Circle(r)` → area `3.14159 * r * r`\n\n"
               "The code at the bottom reads lines like `rectangle 3 4` or `circle 2` and prints each area rounded to 2 decimals.",
  "starter": "class Shape:\n    def area(self):\n        return 0\n\n\nclass Rectangle(Shape):\n    def __init__(self, w, h):\n        pass\n\n    # override area()\n\n\nclass Circle(Shape):\n    def __init__(self, r):\n        pass\n\n    # override area()\n\n\nn = int(input())\nfor i in range(n):\n    parts = input().split()\n    if parts[0] == \"rectangle\":\n        s = Rectangle(float(parts[1]), float(parts[2]))\n    else:\n        s = Circle(float(parts[1]))\n    print(round(s.area(), 2))\n",
  "solution": "class Shape:\n    def area(self):\n        return 0\n\n\nclass Rectangle(Shape):\n    def __init__(self, w, h):\n        self.w = w\n        self.h = h\n\n    def area(self):\n        return self.w * self.h\n\n\nclass Circle(Shape):\n    def __init__(self, r):\n        self.r = r\n\n    def area(self):\n        return 3.14159 * self.r * self.r\n\n\nn = int(input())\nfor i in range(n):\n    parts = input().split()\n    if parts[0] == \"rectangle\":\n        s = Rectangle(float(parts[1]), float(parts[2]))\n    else:\n        s = Circle(float(parts[1]))\n    print(round(s.area(), 2))\n",
  "tests": [T("2\nrectangle 3 4\ncircle 1\n", "12.0\n3.14"), T("1\ncircle 2\n", "12.57"),
            T("3\nrectangle 2.5 2\ncircle 10\nrectangle 1 1\n", "5.0\n314.16\n1.0")], "samples": 2},
 {"id": "p2", "title": "Vector addition (operator overloading)",
  "statement": "Complete the class `Vector`:\n\n"
               "- `__init__(self, x, y)` stores x and y\n"
               "- `__add__(self, other)` returns a **new** Vector with the sums of x and y\n"
               "- `__str__(self)` returns text like `Vector(4, 6)`\n\n"
               "The code at the bottom reads two vectors (each line: `x y`) and prints their sum.",
  "starter": "class Vector:\n    def __init__(self, x, y):\n        pass\n\n    def __add__(self, other):\n        pass\n\n    def __str__(self):\n        pass\n\n\nx1, y1 = [int(v) for v in input().split()]\nx2, y2 = [int(v) for v in input().split()]\nprint(Vector(x1, y1) + Vector(x2, y2))\n",
  "solution": "class Vector:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n\n    def __add__(self, other):\n        return Vector(self.x + other.x, self.y + other.y)\n\n    def __str__(self):\n        return \"Vector(\" + str(self.x) + \", \" + str(self.y) + \")\"\n\n\nx1, y1 = [int(v) for v in input().split()]\nx2, y2 = [int(v) for v in input().split()]\nprint(Vector(x1, y1) + Vector(x2, y2))\n",
  "tests": [T("1 2\n3 4\n", "Vector(4, 6)"), T("2 10\n5 -2\n", "Vector(7, 8)"), T("0 0\n0 0\n", "Vector(0, 0)"),
            T("-5 -5\n10 3\n", "Vector(5, -2)")], "samples": 2},
 {"id": "p3", "title": "Hidden counter (data hiding)",
  "statement": "Complete the class `Counter`. Store the count in a **hidden** attribute named `__count` (two underscores) "
               "that starts at 0.\n\n- `increment(self)` adds 1\n- `get(self)` returns the count\n\n"
               "The code at the bottom reads `n`, calls `increment()` n times, prints the count, and then checks that the "
               "hidden name exists by printing `hasattr(c, '_Counter__count')` (should be `True`).",
  "starter": "class Counter:\n    def __init__(self):\n        pass\n\n    def increment(self):\n        pass\n\n    def get(self):\n        pass\n\n\nn = int(input())\nc = Counter()\nfor i in range(n):\n    c.increment()\nprint(c.get())\nprint(hasattr(c, '_Counter__count'))\n",
  "solution": "class Counter:\n    def __init__(self):\n        self.__count = 0\n\n    def increment(self):\n        self.__count += 1\n\n    def get(self):\n        return self.__count\n\n\nn = int(input())\nc = Counter()\nfor i in range(n):\n    c.increment()\nprint(c.get())\nprint(hasattr(c, '_Counter__count'))\n",
  "tests": [T("3\n", "3\nTrue"), T("0\n", "0\nTrue"), T("25\n", "25\nTrue")], "samples": 1},
],
},
# ---------------------------------------------------------------- FINAL
{
"id": "final", "day": None, "title": "Final Test",
"slides": "All three decks",
"topics": ["Covers everything from Day 1 to Day 10", "20 quiz questions (timed: 30 minutes)", "4 programming problems"],
"quiz_minutes": 30,
"quiz": [
 Q("What is the output?", ["<class 'int'>", "<class 'float'>", "3", "3.0"], 1, "/ always returns a float in Python 3.",
   code="print(type(3 / 1))", check=True),
 Q("What is the output in Python 3?", ["3", "2", "2.0", "3.0"], 1, "Python 3 rounds ties to the nearest even number.",
   code="print(round(2.5))", check=True),
 Q("What is the output?", ["Python", "Pyhon", "Pthon", "Error"], 1, "\"thon\"[1:] is \"hon\".",
   code="print(\"Py\" + \"thon\"[1:])", check=True),
 Q("What is the output?", ["1", "3", "-1", "Error"], 1, "Index -1 is the last item.",
   code="print([1, 2, 3][-1])", check=True),
 Q("What happens when you run this code?", ["t becomes (5, 2, 3)", "TypeError: tuples cannot be changed", "t becomes [5, 2, 3]", "Nothing"], 1,
   "Tuples are immutable.", code="t = (1, 2, 3)\nt[0] = 5"),
 Q("What is the output?", ["{1, 2, 2, 3}", "{1, 2, 3}", "{2}", "[1, 2, 3]"], 1, "Union, with no duplicates.",
   code="print({1, 2} | {2, 3})", check=True),
 Q("What is the output?", ["['a', 'b']", "[1, 2]", "[('a', 1), ('b', 2)]", "{'a': 1, 'b': 2}"], 2, "items() gives (key, value) pairs.",
   code="d = {'a': 1, 'b': 2}\nprint(list(d.items()))", check=True),
 Q("What is the output?", ["4.5 1", "4 1", "4 0", "5 1"], 1, "9 // 2 is 4 and 9 % 2 is 1.",
   code="print(9 // 2, 9 % 2)", check=True),
 Q("What is the output?", ["False False", "True True", "False True", "True False"], 2,
   "0 is false, but \"0\" is a non-empty string, which is true.",
   code="print(bool(0), bool(\"0\"))", check=True),
 Q("What is the output?", ["big", "small", "True", "Error"], 0, "This is the conditional (ternary) operator.",
   code="x = 5\nprint(\"big\" if x > 3 else \"small\")", check=True),
 Q("What is the output?", ["1,4,9,", "1,4,9,16,", "0,1,4,", "1 4 9"], 0, "range(1, 4) is 1, 2, 3.",
   code="for i in range(1, 4):\n    print(i * i, end=\",\")", check=True),
 Q("What is the output?", ["1", "0", "-2", "Infinite loop"], 2, "i goes 10, 7, 4, 1, -2.",
   code="i = 10\nwhile i > 0:\n    i -= 3\nprint(i)", check=True),
 Q("What is the output?", ["1", "3", "(1, 2, 3)", "Error"], 1, "*args collects all positional arguments into a tuple.",
   code="def f(*args):\n    return len(args)\n\nprint(f(1, 2, 3))", check=True),
 Q("What is the output?", ["[1, 2, 3]", "[3, 2, 1]", "None", "[3, 1, 2]"], 1, "sorted() returns a new sorted list.",
   code="print(sorted([3, 1, 2], reverse=True))", check=True),
 Q("What does  open('data.txt', 'w')  do if data.txt already exists?", ["Raises an error", "Adds to the end of the file",
   "Empties the file and writes from the start", "Opens it read-only"], 2, "'w' overwrites an existing file."),
 Q("How many exceptions can a single except clause handle?", ["Only one", "One or more, listed as a tuple: except (TypeError, ValueError):",
   "None", "Exactly two"], 1, "An except clause may name multiple exceptions as a parenthesized tuple."),
 Q("What is the output?", ["0", "1", "2", "Error"], 2, "count is a class variable increased by each new object.",
   code="class A:\n    count = 0\n    def __init__(self):\n        A.count += 1\n\nA()\nA()\nprint(A.count)", check=True),
 Q("What is the output?", ["hello", "hello world", "2", "11"], 2, "split() breaks the string into a list of 2 words.",
   code="print(len(\"hello world\".split()))", check=True),
 Q("What does  import mymodule  do the second time it runs in the same program?",
   ["Runs the module code again", "Nothing new — a module is only imported once per session", "Raises an error", "Deletes the module"], 1,
   "Use importlib.reload() if you really need to load it again."),
 Q("What is the output?", ["None", "Woof", "Animal", "Error"], 1, "Dog overrides sound().",
   code="class Animal:\n    def sound(self):\n        return \"Animal\"\n\nclass Dog(Animal):\n    def sound(self):\n        return \"Woof\"\n\na = Dog()\nprint(a.sound())", check=True),
],
"problems": [
 {"id": "p1", "title": "Count the vowels",
  "statement": "Read a line of text and print how many vowels (`a e i o u`, upper or lower case) it contains.",
  "starter": "text = input()\n\n",
  "solution": "text = input()\ncount = 0\nfor ch in text.lower():\n    if ch in \"aeiou\":\n        count += 1\nprint(count)\n",
  "tests": [T("Hello World\n", "3"), T("Python\n", "1"), T("AEIOU aeiou\n", "10"), T("rhythm\n", "0"),
            T("Programming in Python is fun\n", "7")], "samples": 2},
 {"id": "p2", "title": "Word frequency",
  "statement": "Read a line of lowercase words separated by spaces. For each **distinct** word, in **alphabetical order**, "
               "print the word and how many times it appears, separated by a space.\n\n"
               "Example: `the cat and the hat` →\n\n```\nand 1\ncat 1\nhat 1\nthe 2\n```",
  "starter": "words = input().split()\n\n",
  "solution": "words = input().split()\ncounts = {}\nfor w in words:\n    counts[w] = counts.get(w, 0) + 1\nfor w in sorted(counts):\n    print(w, counts[w])\n",
  "tests": [T("the cat and the hat\n", "and 1\ncat 1\nhat 1\nthe 2"), T("a a a\n", "a 3"),
            T("python is easy and python is fun\n", "and 1\neasy 1\nfun 1\nis 2\npython 2")], "samples": 2},
 {"id": "p3", "title": "Second largest",
  "statement": "Read a line of whole numbers. Print the **second largest distinct** number. "
               "If there is no such number (all numbers are equal), print `None`.\n\n"
               "Example: `4 9 2 9 7` → `7`",
  "starter": "nums = [int(x) for x in input().split()]\n\n",
  "solution": "nums = [int(x) for x in input().split()]\nunique = sorted(set(nums))\nif len(unique) < 2:\n    print(\"None\")\nelse:\n    print(unique[-2])\n",
  "tests": [T("4 9 2 9 7\n", "7"), T("5 5 5\n", "None"), T("1 2\n", "1"), T("-1 -5 -3\n", "-3"), T("42\n", "None")], "samples": 2},
 {"id": "p4", "title": "Student report (class)",
  "statement": "Complete the class `Student`:\n\n"
               "- `__init__(self, name, marks)` stores the name and the list of marks\n"
               "- `average(self)` returns the average of the marks\n"
               "- `grade(self)` returns `A` (average ≥ 90), `B` (≥ 75), `C` (≥ 50) or `F`\n\n"
               "The code at the bottom reads `n` lines like `Ravi 90 85 100` and prints `name average grade`, "
               "with the average shown with 2 decimal places.",
  "starter": "class Student:\n    def __init__(self, name, marks):\n        pass\n\n    def average(self):\n        pass\n\n    def grade(self):\n        pass\n\n\nn = int(input())\nfor i in range(n):\n    parts = input().split()\n    s = Student(parts[0], [int(m) for m in parts[1:]])\n    print(s.name, f\"{s.average():.2f}\", s.grade())\n",
  "solution": "class Student:\n    def __init__(self, name, marks):\n        self.name = name\n        self.marks = marks\n\n    def average(self):\n        return sum(self.marks) / len(self.marks)\n\n    def grade(self):\n        avg = self.average()\n        if avg >= 90:\n            return \"A\"\n        elif avg >= 75:\n            return \"B\"\n        elif avg >= 50:\n            return \"C\"\n        return \"F\"\n\n\nn = int(input())\nfor i in range(n):\n    parts = input().split()\n    s = Student(parts[0], [int(m) for m in parts[1:]])\n    print(s.name, f\"{s.average():.2f}\", s.grade())\n",
  "tests": [T("2\nRavi 90 85 100\nPriya 40 50 45\n", "Ravi 91.67 A\nPriya 45.00 F"),
            T("1\nArun 75 75\n", "Arun 75.00 B"),
            T("3\nMeena 50\nJohn 89 90\nSara 100 100 100 100\n", "Meena 50.00 C\nJohn 89.50 B\nSara 100.00 A")], "samples": 1},
],
},
]

UNIT_BY_ID = {u["id"]: u for u in UNITS}


def get_problem(unit_id, problem_id):
    unit = UNIT_BY_ID.get(unit_id)
    if not unit:
        return None
    for p in unit["problems"]:
        if p["id"] == problem_id:
            return p
    return None

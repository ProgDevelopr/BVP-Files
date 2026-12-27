<p align="center">
<img src="bvp.svg" alt="Logo" width="150" height="150">
</p>
<h1 align="center">Bracket Value Pairs (BVP)</h1>

#### A custom file extension to store key-value pairs while supporting value unpacking (using values declared with keys before)


Values can reference other keys with `[other_key]`, and those references are
resolved when the file is loaded — so you can build values out of values
declared earlier in the same file.

## Syntax

| Construct | Meaning |
|---|---|
| `[key] value` | Define `key` with `value`. |
| `# comment` | Whole-line comment. (ignored) |
| `value # comment` | Inline comment. (stripped) |
| `[other_key]` | Reference, replaced with `other_key`'s value. |
| `[[...]]` | Literal brackets, not a reference. |
| `[missing_key]` | Unresolved reference, becomes `missing_key`. |

### Rules

- A key must be the first thing on the line, wrapped in `[` `]`.
- A key may only reference keys defined **above it** in the file.
- `[known]` resolves to the value; `[unknown]` becomes `unknown`.
- `[[` and `]]` are escapes for literal `[` and `]`.
- `#` starts a comment, whole-line or inline.
- Surrounding whitespace around keys and values is stripped.

### Example

```
# app.bvp
[app_name]        nimbus
[app_version]     1.4.2
[home_dir]        ~/.nimbus
[log_dir]         [home_dir]/logs
[log_file]        [log_dir]/nimbus.log
[greeting]        [app_name] v[app_version] says hello
[literal_brackets] written [[like this]] in docs
[unresolved]      see [does_not_exist] for details
```

## Python API

The BVP intrepeter -if you want to call it that- is built with python, and you can use it to do stuff with `.bvp` files.

### Example
```
"""A demo of how BVPs can be used."""

from bvp import BVPFile

# Creates a new BVP file object.
my_bvp = BVPFile("test.bvp")

# The dictionary that represents the BVP file.
print(my_bvp.content)

# Writes/Appends the file with **kwargs.
my_bvp.add_kwargs(key1="value1")  # append=False (by default) will write to the file.

# Same thing, but with a dictionary.
my_bvp.add_dict(append=True, d={"key2": "[key1] and value2"})

print(my_bvp["key2"])  # Returns the value of key2.
print(my_bvp["key69"])  # If key69 doesn't exist, it will return None.

# .get(key, warn=True) on the other hand will warn you if the key doesn't exist.
print(my_bvp.get("key69"))
# This can be supressed:
print(my_bvp.get("key69", warn=False))

# We can loop over the dictionary (k-v pairs) by using the variable itself.
for k, v in my_bvp:
    pass  # Add your logic here.

# If you want to make a for loop to pretty print the dict, you don't have to.
# BVPFile has it's own pretty print function:
my_bvp.pprint(inform_if_empty=True)  # inform_if_empty will notify if the file is empty.
# It can be supressed using ...=False.

# For comparisons:

print(my_bvp == {'key1': 'value1', 'key2': 'value1 and value2'})
print(my_bvp != {'key1': 'value1', 'key2': '[key2] and value2'})

# And finally, booleans and lengths.

print(len(my_bvp)) # The amount of keys.
print(bool(my_bvp)) # Checks if the dictionary (mimicing the file.) is empty or not.
```
You can find this code in `test.py`, and run it for yourself.

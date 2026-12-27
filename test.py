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

print(my_bvp == {"key1": "value1", "key2": "value1 and value2"})
print(my_bvp != {"key1": "value1", "key2": "[key2] and value2"})

# And finally, booleans and lengths.

print(len(my_bvp))  # The amount of keys.
print(bool(my_bvp))  # Checks if the dictionary (mimicking the file.) is empty or not.

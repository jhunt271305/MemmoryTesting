MEMORY_SIZE = 20

memory = [None] * MEMORY_SIZE

# Initial sleeping jobs
jobs = {
    1: 2,
    2: 3,
    3: 4,
    4: 3,
    5: 2,
    6: 3,
    7: 2
}

# Allocate sleeping processes
index = 0

for job_id, size in jobs.items():

    for i in range(size):
        memory[index] = f"J{job_id}"
        index += 1

print("Initial Memory")
print(memory)

# Simulate sleeping processes being swapped
for i in range(8):
    memory[i] = None

file_fragments = [28, 5, 12, 13, 1, 4]

print("\nFragments Found:")
for fragment in file_fragments:
    print(f"Block {fragment}")

file_size = 8

start = None
count = 0

for i in range(MEMORY_SIZE):

    if memory[i] is None:

        if start is None:
            start = i

        count += 1

        if count >= file_size:
            break

    else:

        start = None
        count = 0

if start is not None:

    for i in range(start, start + file_size):
        memory[i] = "FILE"

    print("\nFile Loaded")
    print(memory)

else:

    print("Not enough memory")

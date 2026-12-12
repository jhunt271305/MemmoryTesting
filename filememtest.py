# ======================================================
# Memory Management Project 2
#
# Simulates loading fragmented files from disk into memory
#
# Memory Size = 20 KB
# Page Size = 1 KB
#
# Supports Multiple Files
# ======================================================

TOTAL_MEMORY = 20

memory = [None] * TOTAL_MEMORY


# ------------------------------------------------------
# Initial Jobs (all sleep after execution interval)
# ------------------------------------------------------

jobs = [
    {"id": 1, "size": 2},
    {"id": 2, "size": 3},
    {"id": 3, "size": 4},
    {"id": 4, "size": 3},
    {"id": 5, "size": 2},
    {"id": 6, "size": 3},
    {"id": 7, "size": 2},
]


# ------------------------------------------------------
# Files to Test
#
# File A = Assignment Example
# File B & C = Additional test cases
# ------------------------------------------------------

files = [
    {
        "name": "FileA",
        "size": 8,
        "load_time": 12,
        "unload_time": 16,
        "blocks": [28, 5, 12, 13, 1, 4]
    },
    {
        "name": "FileB",
        "size": 4,
        "load_time": 18,
        "unload_time": 22,
        "blocks": [7, 19, 2, 11]
    },
    {
        "name": "FileC",
        "size": 6,
        "load_time": 24,
        "unload_time": 29,
        "blocks": [24, 8, 17, 3, 14, 20]
    }
]


# ------------------------------------------------------
# Utility Functions
# ------------------------------------------------------

def memory_string():
    return " ".join(
        str(x) if x is not None else "-"
        for x in memory
    )


def write_line(text):
    output.append(text)
    print(text)


# ------------------------------------------------------
# First-Fit Memory Allocator
# ------------------------------------------------------

def allocate_file(file_name, size):

    count = 0
    start = None

    for i in range(TOTAL_MEMORY):

        if memory[i] is None:

            if start is None:
                start = i

            count += 1

            if count >= size:

                allocated_frames = []

                for j in range(start, start + size):
                    memory[j] = file_name
                    allocated_frames.append(j)

                return allocated_frames

        else:
            start = None
            count = 0

    return None


# ------------------------------------------------------
# Deallocate
# ------------------------------------------------------

def free_file(file_name):

    for i in range(TOTAL_MEMORY):

        if memory[i] == file_name:
            memory[i] = None


# ------------------------------------------------------
# Allocate Initial Sleeping Jobs
# ------------------------------------------------------

current_frame = 0

for job in jobs:

    for _ in range(job["size"]):

        if current_frame < TOTAL_MEMORY:

            memory[current_frame] = f"J{job['id']}"
            current_frame += 1


# ------------------------------------------------------
# Simulation
# ------------------------------------------------------

output = []

write_line("========================================")
write_line("MEMORY MANAGEMENT PROJECT 2")
write_line("========================================")
write_line("")

write_line("INITIAL MEMORY STATE")
write_line(memory_string())
write_line("")

loaded_files = {}

for time in range(0, 31):

    write_line(f"TIME INTERVAL {time}")

    # --------------------------------------------------
    # Load Files
    # --------------------------------------------------

    for file in files:

        if file["load_time"] == time:

            write_line("")
            write_line(f"Loading {file['name']}")

            write_line(
                f"File Size: {file['size']} KB"
            )

            write_line(
                f"Required Memory Pages: {file['size']}"
            )

            write_line(
                f"Disk Blocks: {file['blocks']}"
            )

            frames = allocate_file(
                file["name"],
                file["size"]
            )

            if frames:

                loaded_files[file["name"]] = frames

                write_line(
                    f"{file['name']} Loaded"
                )

                write_line(
                    f"Allocated Frames: {frames}"
                )

            else:

                # Free sleeping jobs if needed

                freed = 0

                for i in range(TOTAL_MEMORY):

                    if (
                        memory[i] is not None
                        and str(memory[i]).startswith("J")
                    ):

                        memory[i] = None
                        freed += 1

                        if freed >= file["size"]:
                            break

                frames = allocate_file(
                    file["name"],
                    file["size"]
                )

                if frames:

                    loaded_files[file["name"]] = frames

                    write_line(
                        "Memory Reclaimed"
                    )

                    write_line(
                        f"{file['name']} Loaded"
                    )

                    write_line(
                        f"Allocated Frames: {frames}"
                    )

                else:

                    write_line(
                        f"Unable to Allocate {file['name']}"
                    )

            write_line("")
            write_line(memory_string())
            write_line("")

    # --------------------------------------------------
    # Unload Files
    # --------------------------------------------------

    for file in files:

        if file["unload_time"] == time:

            write_line("")
            write_line(
                f"Removing {file['name']}"
            )

            free_file(file["name"])

            write_line(
                "Memory After Removal:"
            )

            write_line(memory_string())
            write_line("")

# ------------------------------------------------------
# Final Memory State
# ------------------------------------------------------

write_line("")
write_line("========================================")
write_line("FINAL MEMORY STATE")
write_line("========================================")
write_line(memory_string())

# ------------------------------------------------------
# Save Report
# ------------------------------------------------------

with open("memory_file_report.txt", "w") as report:

    for line in output:
        report.write(line + "\n")

print("")
print("Report written to memory_file_report.txt")
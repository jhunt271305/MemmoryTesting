from collections import deque

TOTAL_MEMORY = 20
PAGE_SIZE = 1

class Job:
    def __init__(self, jid, start, size, interval, end_state):
        self.jid = int(jid)
        self.start = int(start)
        self.size = int(size)
        self.interval = int(interval)
        self.end_state = end_state

        self.finish_time = self.start + self.interval
        self.frames = []

def load_jobs(filename):
    jobs = []

    with open(filename, "r") as file:
        for line in file:
            if line.strip():
                jobs.append(Job(*line.strip().split(",")))

    return jobs


####################################################
# ALLOCATION ALGORITHMS
####################################################

def get_holes(memory):
    holes = []
    start = None

    for i in range(len(memory)):
        if memory[i] is None:
            if start is None:
                start = i
        else:
            if start is not None:
                holes.append((start, i - start))
                start = None

    if start is not None:
        holes.append((start, len(memory) - start))

    return holes

def first_fit(memory, size):

    for start, length in get_holes(memory):
        if length >= size:
            return start

    return None

def best_fit(memory, size):

    candidates = [
        hole for hole in get_holes(memory)
        if hole[1] >= size
    ]

    if not candidates:
        return None

    return min(candidates, key=lambda x: x[1])[0]

def worst_fit(memory, size):

    candidates = [
        hole for hole in get_holes(memory)
        if hole[1] >= size
    ]

    if not candidates:
        return None

    return max(candidates, key=lambda x: x[1])[0]

####################################################
# MEMORY HELPERS
####################################################

def allocate(memory, job, start_index):

    frames = []

    for i in range(start_index, start_index + job.size):
        memory[i] = job.jid
        frames.append(i)

    job.frames = frames

def deallocate(memory, job):

    for frame in job.frames:
        memory[frame] = None

    job.frames = []

def memory_string(memory):

    result = []

    for frame in memory:
        if frame is None:
            result.append("-")
        else:
            result.append(str(frame))

    return " ".join(result)

####################################################
# SIMULATION
####################################################

def run_simulation(jobs, algorithm_name):

    if algorithm_name == "FIRST":
        allocator = first_fit
    elif algorithm_name == "BEST":
        allocator = best_fit
    else:
        allocator = worst_fit

    memory = [None] * TOTAL_MEMORY

    active_jobs = []
    fifo_sleep = deque()

    current_time = 0
    end_time = max(j.finish_time for j in jobs) + 5

    report = []

    report.append("=" * 70)
    report.append(f"{algorithm_name} FIT SIMULATION")
    report.append("=" * 70)

    while current_time <= end_time:

        # Complete jobs
        for job in active_jobs[:]:

            if job.finish_time == current_time:

                if job.end_state.upper() == "END":

                    deallocate(memory, job)

                    report.append(
                        f"Time {current_time}: Job {job.jid} ENDED"
                    )

                    active_jobs.remove(job)

                else:

                    fifo_sleep.append(job)

                    report.append(
                        f"Time {current_time}: Job {job.jid} SLEEP"
                    )

                    active_jobs.remove(job)

        # New arrivals
        arrivals = [
            j for j in jobs
            if j.start == current_time
        ]

        for job in arrivals:

            position = allocator(memory, job.size)

            while position is None and fifo_sleep:

                victim = fifo_sleep.popleft()

                deallocate(memory, victim)

                report.append(
                    f"Time {current_time}: Replaced Sleeping Job {victim.jid}"
                )

                position = allocator(memory, job.size)

            if position is not None:

                allocate(memory, job, position)

                active_jobs.append(job)

                report.append(
                    f"Time {current_time}: Allocated Job {job.jid}"
                )

            else:

                report.append(
                    f"Time {current_time}: Job {job.jid} WAITING"
                )

        report.append(
            f"Memory @ {current_time}: "
            f"{memory_string(memory)}"
        )

        current_time += 1

    report.append("")
    report.append("FINAL MEMORY STATE")
    report.append(memory_string(memory))
    report.append("")

    return report

####################################################
# MAIN
####################################################

jobs = load_jobs("jobs.txt")

results = []

for algorithm in ["FIRST", "BEST", "WORST"]:

    results.extend(run_simulation(jobs, algorithm))
    results.append("\n")

with open("memory_report.txt", "w") as outfile:

    for line in results:
        outfile.write(line + "\n")

print("Simulation complete.")
print("Output written to memory_report.txt")

from collections import deque

TOTAL_MEMORY = 20
PAGE_SIZE = 1

class Job:
    def __init__(self, jid, start, size, interval, end_state):
        self.jid = int(jid)
        self.start = int(start)
        self.size = int(size)
        self.interval = int(interval)
        self.end_state = end_state.strip()
        self.finish_time = self.start + self.interval
        self.frames = []
        self.allocated = False
        self.sleeping = False

def load_jobs(filename):
    jobs = []
    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if line and not line.startswith("#"):
                parts = line.split(",")
                jobs.append(Job(*parts))
    return jobs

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
    candidates = [h for h in get_holes(memory) if h[1] >= size]
    if not candidates:
        return None
    return min(candidates, key=lambda x: x[1])[0]

def worst_fit(memory, size):
    candidates = [h for h in get_holes(memory) if h[1] >= size]
    if not candidates:
        return None
    return max(candidates, key=lambda x: x[1])[0]

def allocate(memory, job, start_index):
    frames = []
    for i in range(start_index, start_index + job.size):
        memory[i] = job.jid
        frames.append(i)
    job.frames = frames
    job.allocated = True
    job.sleeping = False

def deallocate(memory, job):
    for frame in job.frames:
        memory[frame] = None
    job.frames = []
    job.allocated = False

def memory_string(memory):
    return " ".join("-" if f is None else str(f) for f in memory)

def try_allocate(memory, job, allocator, sleep_queue, report, current_time):
    """Try to allocate a job, replacing sleeping jobs via FIFO if needed."""
    position = allocator(memory, job.size)
    while position is None and sleep_queue:
        victim = sleep_queue.popleft()
        deallocate(memory, victim)
        report.append(f"Time {current_time}: Replaced Sleeping Job {victim.jid}")
        position = allocator(memory, job.size)
    if position is not None:
        allocate(memory, job, position)
        # If this job was waiting, start its interval from now
        if current_time > job.start:
            job.finish_time = current_time + job.interval
        return True
    return False

def run_simulation(jobs, algorithm_name):
    if algorithm_name == "FIRST":
        allocator = first_fit
    elif algorithm_name == "BEST":
        allocator = best_fit
    else:
        allocator = worst_fit

    memory = [None] * TOTAL_MEMORY
    active_jobs = []          # currently running (allocated and not finished)
    sleep_queue = deque()     # sleeping jobs (still occupying memory until replaced)
    waiting_queue = deque()   # jobs that could not be allocated yet

    current_time = 0
    end_time = max(j.finish_time for j in jobs) + 10

    report = []
    report.append("=" * 70)
    report.append(f"{algorithm_name} FIT SIMULATION")
    report.append("=" * 70)

    # Sort jobs by start time for stable arrival order
    jobs_by_start = {}
    for j in jobs:
        jobs_by_start.setdefault(j.start, []).append(j)

    while current_time <= end_time:
        # 1. Complete jobs whose finish time has arrived
        for job in active_jobs[:]:
            if job.finish_time == current_time:
                if job.end_state.upper() == "END":
                    deallocate(memory, job)
                    report.append(f"Time {current_time}: Job {job.jid} ENDED")
                    active_jobs.remove(job)
                else:  # Sleep
                    job.sleeping = True
                    sleep_queue.append(job)
                    report.append(f"Time {current_time}: Job {job.jid} SLEEP")
                    active_jobs.remove(job)

        # 2. New arrivals this time step
        arrivals = jobs_by_start.get(current_time, [])
        for job in arrivals:
            if try_allocate(memory, job, allocator, sleep_queue, report, current_time):
                active_jobs.append(job)
                report.append(f"Time {current_time}: Allocated Job {job.jid}")
            else:
                waiting_queue.append(job)
                report.append(f"Time {current_time}: Job {job.jid} WAITING")

        # 3. Try to allocate any waiting jobs (FIFO)
        still_waiting = deque()
        while waiting_queue:
            job = waiting_queue.popleft()
            if try_allocate(memory, job, allocator, sleep_queue, report, current_time):
                # Adjust finish time so the interval starts when it actually gets allocated
                # (or keep original finish_time — assignment is ambiguous; we keep original
                # so that late allocation may cause immediate finish if finish_time already passed)
                active_jobs.append(job)
                report.append(f"Time {current_time}: Allocated (from waiting) Job {job.jid}")
            else:
                still_waiting.append(job)
        waiting_queue = still_waiting

        # Always record memory state
        report.append(f"Memory @ {current_time}: {memory_string(memory)}")

        current_time += 1

    report.append("")
    report.append("FINAL MEMORY STATE")
    report.append(memory_string(memory))
    report.append("")
    return report

if __name__ == "__main__":
    jobs = load_jobs("jobs.txt")
    results = []
    for algorithm in ["FIRST", "BEST", "WORST"]:
        results.extend(run_simulation(jobs, algorithm))
        results.append("")

    with open("memory_report.txt", "w") as outfile:
        for line in results:
            outfile.write(line + "\n")

    print("Simulation complete. Output written to memory_report.txt")

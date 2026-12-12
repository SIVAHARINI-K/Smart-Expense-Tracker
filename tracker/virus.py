from collections import deque

# Computer Network
network = {
    "PC1": ["PC2", "PC3"],
    "PC2": ["PC4", "PC5"],
    "PC3": ["PC6"],
    "PC4": [],
    "PC5": ["PC7"],
    "PC6": [],
    "PC7": []
}


# BFS Virus Spread Simulation
def virus_spread(network, start):

    visited = set()
    queue = deque([start])
    traversal = []

    visited.add(start)
    minute = 0
    total = 0

    print("╔══════════════════════════════════════════════╗")
    print("║        VIRUS SPREAD SIMULATION (BFS)        ║")
    print("╚══════════════════════════════════════════════╝")

    print(f"\nInitial Infected Computer : {start}")
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    while queue:

        size = len(queue)

        print(f"\nMinute {minute}")
        print("────────────────────────────")

        for _ in range(size):

            computer = queue.popleft()

            total += 1
            traversal.append(computer)

            print(f"🟥 {computer:<5} → Infected")

            for neighbor in network[computer]:

                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        minute += 1

    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    print("Simulation Completed Successfully!\n")

    print("Simulation Summary")
    print("────────────────────────────")
    print(f"Total Computers       : {len(network)}")
    print(f"Computers Infected    : {total}")
    print(f"Starting Computer     : {start}")
    print(f"Time Levels (Minutes) : {minute}")
    print(f"BFS Traversal Order   : {' → '.join(traversal)}")

    print("\n═══════════════════════════════════════════════")
    print("              THANK YOU!")
    print("═══════════════════════════════════════════════")


# Main Program
virus_spread(network, "PC1")
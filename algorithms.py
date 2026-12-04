def fcfs(head, requests):

    current = head

    sequence = [head]
    movements = []
    total_movement = 0

    for request in requests:

        movement = abs(current - request)

        movements.append(
            f"{current} -> {request} = {movement}"
        )

        total_movement += movement

        current = request

        sequence.append(request)

    return {
        "algorithm": "FCFS",
        "initial_head": head,
        "request_queue": requests,
        "sequence": sequence,
        "movements": movements,
        "total_movement": total_movement
    }


def sstf(head, requests):

    current = head
    remaining = requests.copy()

    sequence = [head]
    movements = []
    total_movement = 0

    while remaining:

        closest = min(
            remaining,
            key=lambda x: abs(current - x)
        )

        movement = abs(current - closest)

        movements.append(
            f"{current} -> {closest} = {movement}"
        )

        total_movement += movement

        current = closest

        sequence.append(closest)

        remaining.remove(closest)

    return {
        "algorithm": "SSTF",
        "initial_head": head,
        "request_queue": requests,
        "sequence": sequence,
        "movements": movements,
        "total_movement": total_movement
    }


def scan(head, requests, disk_min, disk_max, direction):

    left = []
    right = []

    for request in requests:

        if request < head:
            left.append(request)
        else:
            right.append(request)

    left.sort()
    right.sort()

    sequence = [head]

    if direction.lower() == "left":

        sequence.extend(reversed(left))

        if sequence[-1] != disk_min:
            sequence.append(disk_min)

        sequence.extend(right)

    else:

        sequence.extend(right)

        if sequence[-1] != disk_max:
            sequence.append(disk_max)

        sequence.extend(reversed(left))

    movements = []
    total_movement = 0

    for i in range(len(sequence) - 1):

        movement = abs(
            sequence[i] - sequence[i + 1]
        )

        movements.append(
            f"{sequence[i]} -> {sequence[i + 1]} = {movement}"
        )

        total_movement += movement

    return {
        "algorithm": "SCAN",
        "initial_head": head,
        "request_queue": requests,
        "sequence": sequence,
        "movements": movements,
        "total_movement": total_movement
    }
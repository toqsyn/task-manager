from enum import Enum


class TaskStatus(str, Enum):
    new = "новая"
    in_progress = "в работе"
    submitted = "сдана"
    accepted = "принята"
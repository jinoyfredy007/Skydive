"""Completed exercise, selected only with --reference."""


def type_text(desktop, text):
    desktop.type_text(text)
    return desktop.observe()

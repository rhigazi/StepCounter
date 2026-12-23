"""Entry point for the offline Step & GPS Tracker Flet app."""

from __future__ import annotations

import flet as ft

from tracker.app import StepCounterApp


async def main(page: ft.Page) -> None:
    await StepCounterApp.create(page)


if __name__ == "__main__":
    ft.run(main)

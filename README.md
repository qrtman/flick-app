# Flick — Smart Living & Residential Community Platform

Interactive web prototype for **Flick**, our Innovation & Entrepreneurship venture uniting smart apartment access hardware with everyday sustainable living and community governance.

## Features

- **Home (`/`):** One-tap quick controls (front door, garage gate, smart lights, smart curtains), interactive NFC Bike Room B lock demo, and Spanish municipal waste collection schedule.
- **Flick Improve (`/improve`):** Residents submit building issues or upgrade proposals, neighbors upvote priorities, and everyone tracks a 6-step implementation status bar (`Suggested → Voting → Under review → Approved → In progress → Done`).
- **Flick Living (`/living`):** Waste collection schedule, building announcements, NFC bike locker control, shared facility booking grid (`Laundry 1`, `Rooftop Terrace`, `Co-working Room`, `Community Room`), AI waste-sorting camera scanner (aligned with Spanish yellow/blue/brown/grey bins), dynamic best-before food reminders, and maintenance issue reporting.
- **Flick Flowers (`/flowers`):** AI plant & flower identifier providing species details, watering schedules, light needs, care tips, and watering reminders.

## Local Development

```bash
npm install
npm run dev
```

## Optional Real AI Vision Key

AI waste sorting and plant identification work offline out of the box with a built-in smart demo mode for live presentations. To enable live cloud vision responses, create a `.env` file based on `.env.example` and add `VITE_OPENAI_API_KEY`.

## Testing & Production Build

```bash
npm test
npm run build
```

---
name: flight-finder
description: Open the offline Flight Finder form or prepare a Skydive prompt for a flight comparison. Use for the Skydive flight form, its reusable rules, or an explicit flight-finder invocation. Ordinary live fare searches belong to a separate workflow.
---

# Flight Finder

Resolve [Flight-search.html](assets/Flight-search.html) relative to this file. The form works offline in a browser with JavaScript. It generates text for Skydive. It has no fare feed.

## Open the form

For a bare invocation, open the bundled HTML in a visible local browser or HTML preview using available host controls. Skip the interview. If the host cannot display local files, provide a clickable local link. If the host requires a deliverable, copy the single HTML file unchanged to a new file in the current task's output folder and link it. Leave existing files and the installed asset intact.

If the traveller supplies details, fill those fields in the visible form when possible. Set the journey type first. Use the same earliest and latest day for a fixed date. Treat sample values as examples. Flag any assumptions before the traveller uses the prompt. Preserve exact airport codes, date windows and bag weights. If a constraint does not fit a control, use Other preferences and avoid contradictory defaults.

## Prepare text

Use **Full prompt** for a single search, **Saved rules** for reusable instructions without trip details, or **Trip only** when the traveller already has the rules. If asked for text, return the selected preview directly. If the form cannot be rendered, follow the corresponding template in the HTML. Ask only about missing details that would change the requested text. Never present sample dates or airports as a real request.

End with the form or prompt. The traveller can paste it into Skydive. Opening the builder does not authorize submitting a search, changing settings, using accounts or making a booking.

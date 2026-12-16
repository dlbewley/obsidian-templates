---
contentType: Meeting
date: <% tp.file.creation_date("YYYY-MM-DDTHH:mm") %>
tags:
  - <% tp.date.now("YYYY-MM") %>
Topics:
  - "[[Topics/Meetings]]"
attendees: []
owners: []
series:
summary:
recording:
---

<% await tp.file.move("/Meetings/" + tp.date.now("YYYY-MM-DD") + " " + tp.file.title) %>

# `=this.file.name`
Date: [[<% tp.date.now("YYYY-MM-DD") %>]]
Series: `=this.series`
Recording: `=this.recording`

## 📚 Documents
## 👥 Attendees
- `=this.attendees`

## 📝 Agenda
-

## 💬 Notes
-

## ✅ Action Items
- \[ \] Task one
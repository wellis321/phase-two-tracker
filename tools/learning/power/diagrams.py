#!/usr/bin/env python3
"""Animated SVG diagrams for the Power Platform course. Square corners, one accent."""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'img', 'learning')
G, INK, MUTED, TINT, PAPER, LINE = '#006A51', '#1a2420', '#4a5550', '#e6f2ee', '#f7f8f7', '#c3ccc7'
W, SEC = 760, 4.0

class D:
    def __init__(s, name, h, title, captions):
        s.name, s.h, s.title, s.caps, s.n = name, h, title, captions, len(captions)
        s.body, s.css, s.k = [], [], 0

    def _vis(s, steps):
        """CSS class that shows an element only during the given step numbers."""
        s.k += 1
        name, frames = 'v%d' % s.k, []
        for i in range(s.n):
            a, b, o = i * 100 / s.n, (i + 1) * 100 / s.n, 1 if i in steps else 0
            frames.append('%.2f%%,%.2f%%{opacity:%d}' % (a + .6, b - .6, o))
        s.css.append('@keyframes %s{%s}.%s{opacity:0;animation:%s %.0fs linear infinite}'
                     % (name, ''.join(frames), name, name, s.n * SEC))
        return name

    def text(s, x, y, t, size=13, fill=INK, bold=False, anchor='middle', cls=''):
        s.body.append('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s"%s%s>%s</text>' % (
            x, y, size, fill, anchor, ' font-weight="700"' if bold else '', ' class="%s"' % cls if cls else '', escape(t)))

    def rect(s, x, y, w, h, fill='#fff', stroke=LINE, sw=1, cls='', dash=False):
        s.body.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="%s"%s%s/>' % (
            x, y, w, h, fill, stroke, sw, ' class="%s"' % cls if cls else '', ' stroke-dasharray="5 4"' if dash else ''))

    def box(s, x, y, w, h, title, subs=(), on=()):
        s.rect(x, y, w, h)
        if on:
            s.rect(x, y, w, h, TINT, G, 2.5, 'hl ' + s._vis(on))
        cy = y + h / 2 - (len(subs) * 17) / 2 + 5
        s.text(x + w / 2, cy, title, 14, INK, True)
        for i, t in enumerate(subs):
            s.text(x + w / 2, cy + 19 + i * 17, t, 12, MUTED)

    def arrow(s, x1, y1, x2, y2, on=()):
        s.body.append('<path d="M%s %sL%s %s" stroke="%s" stroke-width="1.6" fill="none" marker-end="url(#a)"/>' % (x1, y1, x2, y2, MUTED))
        if on:
            s.k += 1
            name = 'm%d' % s.k
            frames = ['0%{opacity:0;transform:translate(' + '%dpx,%dpx)}' % (x1, y1)]
            for i in sorted(on):
                a, b = i * 100 / s.n, (i + 1) * 100 / s.n
                frames.append('%.2f%%{opacity:0;transform:translate(%dpx,%dpx)}' % (a + .1, x1, y1))
                frames.append('%.2f%%{opacity:1;transform:translate(%dpx,%dpx)}' % (a + 1, x1, y1))
                frames.append('%.2f%%{opacity:1;transform:translate(%dpx,%dpx)}' % (a + (b - a) * .7, x2, y2))
                frames.append('%.2f%%{opacity:0;transform:translate(%dpx,%dpx)}' % (b - .3, x2, y2))
            frames.append('100%{opacity:0}')
            s.css.append('@keyframes %s{%s}.%s{opacity:0;animation:%s %.0fs linear infinite}' % (name, ''.join(frames), name, name, s.n * SEC))
            s.body.append('<rect x="-5" y="-5" width="10" height="10" fill="%s" class="dot %s"/>' % (G, name))

    def show(s, steps, x, y, t, size=13, fill=INK, bold=False, anchor='middle'):
        s.text(x, y, t, size, fill, bold, anchor, 'fd ' + s._vis(steps))

    def save(s):
        # caption band inside the frame: one entry per step, up to two lines each
        top = s.h - 66
        s.rect(12, top, W - 24, 54, TINT, G, 1)
        for i, c in enumerate(s.caps):
            lines = c.split('|')
            cls = 'cap ' + s._vis([i])
            for j, t in enumerate(lines):
                s.text(W / 2, top + (33 if len(lines) == 1 else 23) + j * 19, '%s%s' % ('%d. ' % (i + 1) if j == 0 else '', t), 13.5, INK, j == 0, cls=cls)
        s.text(W / 2, top + 33, 'Read the diagram from its labels. Animation is turned off.', 13, INK, cls='still')
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s"><title>%s</title>'
               '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}%s.still{display:none}'
               '@media (prefers-reduced-motion:reduce){.dot,.hl,.cap{display:none}.fd{animation:none;opacity:1}.still{display:inline}}</style>'
               '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="%s"/></marker></defs>'
               '<rect width="%d" height="%d" fill="%s" stroke="%s"/>%s</svg>') % (
            W, s.h, escape(s.title, {'"': '&quot;'}), escape(s.title), ''.join(s.css), MUTED, W, s.h, PAPER, LINE, ''.join(s.body))
        open(os.path.join(OUT, s.name + '.svg'), 'w').write(svg)

def family():
    d = D('pp-family', 400, 'The Power Platform tools around one shared set of data', [
        'The data sits in one place, such as Microsoft Lists or Dataverse.', 'Power Apps gives people screens to see and change it.',
        'Power Automate reacts to changes and does the follow-up work.', 'Power BI makes dashboards. We do without it and build our own overview.',
        'Power Pages lets people outside the organisation reach what they are allowed to.'])
    d.box(290, 118, 180, 90, 'Your data', ['Lists or Dataverse'], on=[0])
    d.box(30, 28, 190, 70, 'Power Apps', ['screens'], on=[1])
    d.box(540, 28, 190, 70, 'Power Automate', ['background work'], on=[2])
    d.box(30, 232, 190, 70, 'Power BI', ['not in our toolkit'], on=[3])
    d.box(540, 232, 190, 70, 'Power Pages', ['external websites'], on=[4])
    d.arrow(220, 78, 290, 128, [1]); d.arrow(470, 128, 540, 78, [2]); d.arrow(290, 198, 220, 252, [3]); d.arrow(540, 252, 470, 198, [4])
    d.save()

def static_dynamic():
    d = D('pp-static-dynamic', 410, 'Copied static pages go stale; one data source keeps every view current', [
        'Static: the same fact is typed into three pages.', 'It changes. Someone updates one page and misses two.',
        'Data driven: the fact is stored once.', 'It changes once, and the app, message and chart all follow.'])
    d.text(190, 34, 'Static pages', 15, INK, True); d.text(570, 34, 'Data driven', 15, INK, True)
    for i, n in enumerate(['Page A', 'Page B', 'Page C']):
        y = 58 + i * 82
        d.box(80, y, 220, 64, n, on=[0] if i else [0, 1])
        d.show([0], 190, y + 54, 'Contact: Sam', 12, MUTED)
        d.show([1, 2, 3], 190, y + 54, 'Contact: Alex' if i == 0 else 'Contact: Sam (out of date)', 12, G if i == 0 else INK, i > 0)
    d.box(420, 140, 120, 64, 'One list', on=[2, 3])
    for i, n in enumerate(['App', 'Message', 'Chart']):
        y = 58 + i * 82
        d.box(620, y, 110, 64, n, on=[3])
        d.arrow(540, 172, 620, y + 32, [3])
    d.show([2], 480, 232, 'Contact: Sam', 13); d.show([3], 480, 232, 'Contact: Alex', 13, G, True)
    d.line = None
    d.save()

def relationships():
    d = D('pp-relationships', 380, 'One category linked to many requests through a lookup', [
        'Each request stores a pointer to a category, not a copy of its details.', 'Following the pointer shows who owns the category.',
        'The owner changes, in one row only.', 'Every linked request now shows the new owner.'])
    d.text(150, 34, 'Categories (one)', 15, INK, True); d.text(590, 34, 'Requests (many)', 15, INK, True)
    d.box(50, 120, 200, 86, 'Equipment', [], on=[2])
    d.show([0, 1], 150, 190, 'Owner: Sam', 13, MUTED); d.show([2, 3], 150, 190, 'Owner: Alex', 13, G, True)
    for i, n in enumerate(['New monitor', 'Broken headset', 'Second keyboard']):
        y = 56 + i * 82
        d.box(480, y, 230, 66, n, [], on=[1, 3])
        d.arrow(480, y + 33, 250, 163, [0, 1])
        d.show([1], 595, y + 55, 'owner: Sam', 12, MUTED); d.show([3], 595, y + 55, 'owner: Alex', 12, G, True)
    d.save()

def permissions():
    d = D('pp-permissions', 380, 'Hiding a column in an app does not stop someone opening the list', [
        'The app is designed to hide the Cost column.', 'In the app, this person does not see costs.',
        'The same person opens the list directly, because they have read access.', 'The cost is visible. Only permissions on the data protect it.'])
    d.box(30, 130, 140, 90, 'Colleague', ['read access'], on=[0, 2])
    d.box(300, 40, 190, 90, 'App', ['Cost column hidden'], on=[0, 1])
    d.box(570, 130, 160, 90, 'List', ['Title, Status, Cost'], on=[3])
    d.arrow(170, 150, 300, 90, [1]); d.arrow(490, 90, 570, 150, [1])
    d.arrow(170, 200, 570, 200, [2])
    d.text(370, 220, 'direct route, around the app', 12, MUTED)
    d.show([1], 395, 160, 'Screen shows: Title, Status', 14, G, True)
    d.show([3], 380, 260, 'Screen shows: Title, Status, Cost £450', 15, INK, True)
    d.save()

def screens():
    d = D('pp-screens', 420, 'Moving through the gallery, detail and form screens of an app', [
        'Browse: a gallery shows one row per request.', 'Tap a row: the detail screen shows that one record.',
        'Edit: a form lets you change it.', 'Save: SubmitForm writes it and the gallery shows the new value.'])
    for x, t in [(40, 'Gallery'), (290, 'Detail'), (540, 'Edit form')]:
        d.rect(x, 50, 180, 270, '#fff', INK, 1.5); d.rect(x, 50, 180, 36, G, G); d.text(x + 90, 73, t, 14, '#fff', True)
    for i, n in enumerate(['New monitor', 'Headset', 'Keyboard']):
        d.rect(50, 100 + i * 56, 160, 46); d.text(60, 128 + i * 56, n, 13, anchor='start')
    d.rect(50, 100, 160, 46, 'none', G, 3, 'hl ' + d._vis([0, 1]))
    d.show([3], 200, 140, 'Done', 11, G, True, 'end')
    d.text(380, 125, 'New monitor', 14, bold=True); d.show([0, 1, 2], 380, 155, 'Status: New', 13); d.show([3], 380, 155, 'Status: Done', 13, G, True)
    d.rect(330, 250, 100, 34, TINT, G); d.text(380, 272, 'Edit', 13, G, True)
    d.text(560, 120, 'Status', 12, MUTED, anchor='start'); d.rect(560, 128, 140, 34)
    d.show([0, 1], 570, 150, 'New', 13, anchor='start'); d.show([2, 3], 570, 150, 'Done', 13, G, True, 'start')
    d.rect(580, 250, 100, 34, G, G); d.text(630, 272, 'Save', 13, '#fff', True)
    d.arrow(220, 123, 290, 123, [1]); d.arrow(470, 267, 540, 267, [2]); d.arrow(630, 336, 130, 336, [3])
    d.save()

def delegation():
    d = D('pp-delegation', 420, 'Delegable queries search every row; non delegable ones search only the first rows', [
        'Delegable: the app sends the question to the data source.', 'All 6,000 rows are searched and every match comes back.',
        'Not delegable: the app first fetches only the first 500 rows.', 'It filters those 500. Matches further down are silently missed.'])
    d.text(380, 32, 'List with 6,000 rows. There are 8 matching requests.', 14, INK, True)
    d.box(40, 70, 150, 90, 'App', ['delegable'], on=[0, 1]); d.box(40, 220, 150, 90, 'App', ['not delegable'], on=[2, 3])
    d.box(520, 70, 200, 90, 'Data source', ['searches 6,000'], on=[1])
    d.rect(520, 190, 200, 44, TINT, G); d.text(620, 217, 'rows 1 to 500', 13, INK, True)
    d.rect(520, 234, 200, 96, '#fff', LINE, 1, dash=True); d.text(620, 276, 'rows 501 to 6,000', 13, MUTED); d.text(620, 298, 'never looked at', 12, MUTED)
    d.arrow(190, 95, 520, 95, [0]); d.arrow(520, 140, 190, 140, [1]); d.arrow(520, 212, 190, 250, [2])
    d.show([0], 355, 84, 'the question', 12, MUTED); d.show([1], 355, 160, '8 matches: correct', 14, G, True)
    d.show([3], 355, 296, '3 matches: wrong, and no error', 14, INK, True)
    d.save()

def flow():
    d = D('pp-flow', 400, 'A flow: new request, condition, approval and notification', [
        'Trigger: a new item is created in the Requests list.', 'Condition: is the estimated cost over 100?',
        'Yes: the flow asks for approval and waits.', 'The approver answers. The status is updated and the requester told.',
        'No approval needed: the flow goes straight to In progress.'])
    d.box(20, 110, 140, 80, 'New request', ['trigger'], on=[0])
    d.box(210, 110, 140, 80, 'Cost over 100?', ['condition'], on=[1])
    d.box(430, 40, 140, 80, 'Approval', ['waits for a person'], on=[2])
    d.box(430, 200, 140, 80, 'In progress', ['no approval'], on=[4])
    d.box(610, 110, 135, 80, 'Update and tell', ['status, message'], on=[3])
    d.arrow(160, 150, 210, 150, [1]); d.arrow(350, 135, 430, 80, [2]); d.arrow(350, 165, 430, 240, [4])
    d.arrow(570, 80, 640, 110, [3]); d.arrow(570, 240, 640, 190, [4])
    d.text(380, 98, 'yes', 13, G, True); d.text(380, 220, 'no', 13, G, True)
    d.save()

def chain(name, title, boxes, caps, h=340, notes=()):
    d = D(name, h, title, caps)
    n = len(boxes); w = 150; gap = (720 - n * w) / (n - 1)
    for i, (t, sub) in enumerate(boxes):
        x = 20 + i * (w + gap)
        d.box(int(x), 80, w, 100, t, [sub], on=[i])
        if i:
            d.arrow(int(x - gap), 130, int(x), 130, [i])
    for steps, x, text in notes:
        d.show(steps, x, 218, text, 13.5, G, True)
    d.save()

def journey():
    d = D('pp-journey', 340, 'The build journey from lists to a web front, each stage added to the last', [
        'Module 2: we design three linked lists.', 'Module 3: we put an app on top of them.', 'Module 4: automations act on changes.',
        'Module 5: we show what is going on.', 'Module 6: we open a private web front.', 'Module 7: we test it and look after it.'])
    for i, (t, sub) in enumerate([('Lists', 'data'), ('App', 'screens'), ('Flows', 'actions'), ('Overview', 'numbers'), ('Website', 'outside'), ('Care', 'launch')]):
        x, y = 20 + i * 122, 190 - i * 28
        d.rect(x, y, 110, 250 - y)
        d.rect(x, y, 110, 250 - y, TINT, G, 2, 'fd ' + d._vis(list(range(i, 6))))
        d.text(x + 55, y + 22, t, 14, INK, True); d.text(x + 55, y + 40, sub, 12, MUTED)
    d.save()

def save_path():
    chain('pp-save', 'A form checks input, saves it and tells the person what happened',
          [('Form', 'person types'), ('Check', 'complete?'), ('List', 'row saved'), ('Message', 'what happened')],
          ['A person fills in the form.', 'Required fields are checked. Save stays disabled until they are complete.',
           'SubmitForm writes one row to the list.', 'A message says whether it worked and what happens next.'])

def reminder():
    chain('pp-reminder', 'A weekly flow finds overdue reviews and tells the owners',
          [('Monday 08:00', 'schedule'), ('Get items', 'filtered'), ('Overdue', '2 of 6'), ('Owner', 'one message')],
          ['The schedule starts the flow. Nobody has to remember.', 'It asks only for resources whose review date has passed.',
           'Two of the six resources come back.', 'Each owner gets one message with what to do.'])

def errors():
    d = D('pp-errors', 390, 'A failure path that tells the owners when the main steps fail', [
        'The main steps run inside a scope called Try.', 'On a good day they succeed and the flow ends.',
        'On a bad day a step inside Try fails.', 'The second scope runs only then, and tells the owners.'])
    d.box(40, 80, 200, 90, 'Try', ['the main steps'], on=[0, 2])
    d.box(500, 40, 220, 80, 'Finished', ['succeeded'], on=[1])
    d.box(500, 190, 220, 90, 'Tell the owners', ['runs after failure'], on=[3])
    d.arrow(240, 105, 500, 80, [1]); d.arrow(240, 145, 500, 235, [3])
    d.text(360, 78, 'success', 13, G, True); d.text(360, 214, 'failed or timed out', 13, G, True)
    d.show([2], 140, 200, 'a step fails', 14, INK, True)
    d.save()

def dashboard():
    d = D('pp-dashboard', 390, 'Rows are counted and drawn as numbers and bars', [
        'The list holds one row per request.', 'The app keeps only the open ones.', 'It counts them for each category.', 'Each count is drawn as a bar with its number.'])
    for i, (t, st) in enumerate([('Equipment', 'open'), ('Access', 'open'), ('Equipment', 'done'), ('Training', 'open'), ('Equipment', 'open')]):
        y = 40 + i * 50
        d.rect(30, y, 240, 40); d.text(40, y + 25, t, 13, anchor='start'); d.text(260, y + 25, st, 12, MUTED, anchor='end')
        if st == 'open':
            d.rect(30, y, 240, 40, 'none', G, 2.5, 'hl ' + d._vis([1, 2]))
    d.text(560, 60, 'Open by category', 15, INK, True)
    for i, (t, n) in enumerate([('Equipment', 2), ('Access', 1), ('Training', 1)]):
        y = 90 + i * 60
        d.text(440, y + 20, t, 13, anchor='end')
        d.show([2, 3], 460, y + 20, str(n) if False else '', 13)
        d.rect(455, y, n * 90, 30, G, G, 1, 'fd ' + d._vis([3]))
        d.show([2, 3], 455 + n * 90 + 18, y + 20, str(n), 15, INK, True)
    d.arrow(290, 160, 350, 160, [2])
    d.save()

def pages_build():
    chain('pp-pages-build', 'A website form adds a row to Dataverse and the team deals with it',
          [('Visitor', 'signs in'), ('Web form', 'Power Pages'), ('Dataverse', 'new row'), ('Our team', 'acts on it')],
          ['A visitor signs in to the private test site.', 'They send a short request through the form.',
           'A row is saved in a Dataverse table, not our SharePoint list.', 'The team picks it up. Joining the two needs a licence check.'])

def pages_security():
    d = D('pp-pages-security', 420, 'Anonymous visitors see public pages; signed in people see only their own records', [
        'A stranger opens the site. They get the Anonymous web role.', 'Public pages are shown. The requests table gives them nothing.',
        'Pat signs in and gets the Authenticated web role.', 'Table permissions return only the rows linked to Pat.'])
    d.box(20, 60, 140, 70, 'Stranger', ['signed out'], on=[0, 1]); d.box(20, 220, 140, 70, 'Pat', ['signed in'], on=[2, 3])
    d.box(250, 60, 190, 70, 'Anonymous role', ['public pages only'], on=[0, 1]); d.box(250, 220, 190, 70, 'Authenticated role', ['own records'], on=[2, 3])
    d.text(630, 48, 'Requests table', 14, INK, True)
    for i, (who, what) in enumerate([('Pat', 'Parking permit'), ('Lee', 'Room booking'), ('Pat', 'Template copy'), ('Kim', 'Access card')]):
        y = 62 + i * 60
        d.rect(540, y, 190, 48); d.text(550, y + 29, '%s: %s' % (who, what), 13, anchor='start')
        if who == 'Pat':
            d.rect(540, y, 190, 48, 'none', G, 3, 'hl ' + d._vis([3]))
    d.arrow(160, 95, 250, 95, [0]); d.arrow(160, 255, 250, 255, [2]); d.arrow(440, 255, 540, 205, [3])
    d.show([1], 490, 100, 'no rows', 14, INK, True)
    d.save()

def environments():
    d = D('pp-environments', 340, 'Work moves from development through test to live as a solution', [
        'Build and change things in development.', 'Package them as a solution and install it in test.',
        'People try it. Problems are fixed back in development, not in test.', 'When it passes, the same package goes to live.'])
    d.box(30, 70, 180, 110, 'Development', ['makers change things', 'made-up data'], on=[0, 2])
    d.box(290, 70, 180, 110, 'Test', ['people try it', 'made-up data'], on=[1, 2])
    d.box(550, 70, 180, 110, 'Live', ['everyone uses it', 'real data'], on=[3])
    d.arrow(210, 105, 290, 105, [1]); d.arrow(290, 150, 210, 150, [2]); d.arrow(470, 125, 550, 125, [3])
    d.text(250, 92, 'solution', 11.5, MUTED); d.text(250, 170, 'fixes', 11.5, MUTED); d.text(510, 112, 'solution', 11.5, MUTED)
    d.save()

for f in (family, static_dynamic, relationships, permissions, screens, delegation, flow, pages_security, environments, journey, save_path, reminder, errors, dashboard, pages_build):
    f()
print('diagrams written')

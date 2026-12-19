# How Much Sky Fits on My Balcony?

On the back of a book I bought when I was a boy, there is a question I still love.

*“Chissà se potrò osservare Mercurio questo mese?”*

I wonder if I’ll be able to see Mercury this month.

The Italian is worth keeping. There is a little hesitation in *chissà*, the sound of somebody who would quite like the answer to be yes.

![The Italian edition of Peter Duffett-Smith’s book beside AstroScope showing the Pleiades over Milan at 19:45.](figures/01-balcony.jpg)

The book was Peter Duffett-Smith’s *Astronomia pratica con l’uso del calcolatore tascabile*, published in Italian by Sansoni. Jupiter takes up half the cover. The other half went to a green pocket calculator. I can’t think of a better picture of what fascinated me then.

What fascinated me was the order of the instructions. You could start with a date, follow a sequence of perfectly ordinary operations and end up knowing where to look for something in the sky. You could then go outside and check.

Years later, with a telescope on my balcony in Milan, I found myself wanting to add two words to the question on the back.

**Dal balcone?** From the balcony?

That small addition took me through a set of Excel spreadsheets, several AI assistants and more than two years of Git history. It also taught me that moving a telescope ten centimetres can matter more to a photograph than improving an astronomical calculation by a second.

## Six lines of Python

A few years ago I came across a website with the algorithms laid out in Excel. I asked Claude to translate them into Python. I had a very specific ambition. I wanted to take just my iPad out onto the balcony and plan a whole night of deep-sky photography.

In retracing those steps I found the [Cambridge companion site](https://www.cambridge.org/practicalastronomy) for the [2011 fourth edition](https://doi.org/10.1017/CBO9780511861161), which Duffett-Smith wrote with Jonathan Zwart. By then the words *or Spreadsheet* had made it into the English title. I can’t tell from my Git history which page I originally visited. I can tell you what happened when I opened the authors’ [Excel archive](https://drupal-s3fs-prod.s3.eu-west-1.amazonaws.com/resources/academic/2615/2593/8599/pawycos.zip).

Inside `Time_-_Excel.zip` is a workbook called `HMSDH.xls`. Cells C3 to C5 contain 18 hours, 31 minutes and 27 seconds. The task is to express that time as decimal hours.

![The Sansoni title page and the HMSDH worksheet example. Divide 27 by 60, add 31, divide by 60 again and add 18 to obtain 18.5241667 hours.](figures/02-spreadsheet.jpg)

The spreadsheet stores **18.524166666666666**. I fed the same three numbers to AstroScope 1.4.2 and got the same string of digits.

Then I went looking for the function. There it was in [my first commit](https://github.com/popoloni/astropy/blob/867e9bbff7cae709078b01aad4d11db44f3d4dc4/astropy.py#L511-L516), called `hms_dh`. I put it next to [the function in today’s app](https://github.com/popoloni/astropy/blob/47c23cff7dbeed5e2bd6671f9bea352dfefdf022/astronomy/coordinates.py#L27-L32). All six lines had survived, right down to the intermediate variables A, B and C.

I normally have fairly strong views about calling variables A, B and C. On this occasion I was very glad nobody had improved them.

## My first balcony was four numbers

There is a small naming problem I should own up to. I called my repository [popoloni/astropy](https://github.com/popoloni/astropy). [Astropy](https://www.astropy.org/) is also the name of the scientific Python library I would have loved to use. The two projects are independent.

My iPad could run Python and some useful packages. The first script imported NumPy, Matplotlib and pytz. What I couldn’t do in that setup was install the full astronomy stack I wanted. The arithmetic would have to travel with me. The early version ran, but I didn’t trust its predictions enough to give a clear night over to them. And I wanted an app.

The [first commit, dated 16 November 2024](https://github.com/popoloni/astropy/blob/867e9bbff7cae709078b01aad4d11db44f3d4dc4/astropy.py#L18-L36), already had three ways of deciding what made a good night. I could favour long observing windows, fit in more objects or aim for better signal. For all that sophistication, my entire balcony consisted of four numbers.

**20° to 75° above the horizon. 75° to 160° clockwise from north.**

If an object was inside that rectangle, I could see it. Or so I hoped.

In May 2025 I was fixing [reports generated after midnight](https://github.com/popoloni/astropy/commit/e8e30ce58b3188c6d6a5455397125bf0f7940d06). Which night is “tonight” at one in the morning? A week later came [mosaics for the Vespera](https://github.com/popoloni/astropy/commit/b6ff5b74f83bc3f861a677d003f80e37ec1223f0) and [Pythonista fixes](https://github.com/popoloni/astropy/commit/6a8d867f3602045313a30cd64d6b8bac66781ed6). By June I had tried a [mobile interface in Kivy](https://github.com/popoloni/astropy/commit/7b321877c25655b88ca0076de11dc4f32bc6c783) and [renamed the original script](https://github.com/popoloni/astropy/commit/00ae3625c912be0673aa3f8f03660b32124b45ac).

My favourite commit message came in April 2026. It reads [“fix O -> N -> E window”](https://github.com/popoloni/astropy/commit/da3a4fb63660e29fedc1d79b2759856e40dede40). O is for *ovest*, west. Today the Cavriglia preset runs from 315° through north to 90°. A star can move from 359° to 1° without disappearing behind a wall. It takes a surprising amount of software to persuade a computer of this.

![Azimuth measured clockwise from north. The Milan limits in 2024 span 85 degrees. The current Cavriglia example spans 135 degrees across north.](figures/03-north.jpg)

## A model called Astra

When [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/) came along in ChatGPT, I thought, what better way to test a model called Astra than to ask it to help me finish the astronomy project I’d dreamed of as a boy?

I asked it to fix the night calculation, handle summer time and bring the iPad app up to the level of my multi-night script. We could use a scientific library to check the maths on a computer. The iPad still had to manage without it.

Then I wrote the sentence that, looking back, I should probably have put first.

*“I approximate them as a rectangle using alt/az coordinate. But this is inaccurate.”*

I use a Vaonis Vespera Passenger in altitude-azimuth mode and a DWARF Mini in either that mode or equatorial mode. The Mini’s wide lens lets me see the neighbourhood around a target. I wanted a way to look ahead through the night with either instrument, including the hours when I’d be asleep.

![AstroScope 1.4.2 in three independent test views. The opening is outlined on the sky, the charts plot a target against time and direction, and night mode uses red.](figures/04-sky.jpg)

I tried the results in Pythonista and Juno and sent back screenshots. One showed the menu drifting across the sky. Only the stars were supposed to move. Another showed a time ruler floating over an altitude chart. Changing telescope and balcony left me staring at *Load failed.*

My favourite small fix is **Restore**. I can zoom in to see exactly what the camera will capture, then go back to the patch of sky I’d been exploring. I’d had to explain why showing me the entire universe again was of very little help.

## Ten centimetres and the Pleiades

Take the Pleiades, M45, at **19:45 CET on 17 December 2026**, the instant on the screen at the start of this story. For the Milan preset, AstroScope puts the centre 51.38° above the horizon at an azimuth of 109.38°.

Here is an experiment you can repeat. I invented a simple opening so that the measurements are explicit. It faces 110° from true north. The ceiling is 120 cm above the lens, the lower edge is 10 cm below it and the sides are 120 cm away on either side. Move the lens straight back from the plane of the opening.

At 80 cm back, the angle up to the ceiling straight ahead is the arctangent of 120 divided by 80, about 56.3°. Look diagonally and the light has further to travel to reach the edge. The ceiling cuts into the sky at a lower angle. That is why a perfectly straight slab produced a curve on my chart.

![Simulation of a single Passenger frame. At 80, 90 and 100 cm back, the last fully clear samples are 19:59, 19:41 and 19:22 CET.](figures/05-setback.jpg)

The middle row is the one I care about. At 90 cm, the centre is still below the 53.13° limit. Once the planner checks the 2.4° × 1.8° camera field, the 50 mm objective and a half-degree safety margin, it can no longer promise a clear frame. *Partial* is a warning. A real photograph might still be fine.

This [simulation](check_balcony.py) assumes zero camera roll and no lens movement during tracking. It samples once a minute from 17:15 to 22:44. The first ten centimetres cost **18 minutes** of usable time in this model. I now have a very good reason to mark where the tripod goes.

## The hour that happens twice

The library I couldn’t use on the balcony turned out to be especially useful back at my desk.

I took four cases from the [accuracy tests](https://github.com/popoloni/astropy/blob/47c23cff7dbeed5e2bd6671f9bea352dfefdf022/tests/test_astronomy_accuracy.py#L203-L244) and ran a separate calculation with [Astropy’s AltAz](https://docs.astropy.org/en/stable/api/astropy.coordinates.AltAz.html). For each object I wanted to know when its centre rose past 35° inside the north-facing opening at Cavriglia. To isolate the clock and coordinate calculations I left out the camera margins.

The [comparison script](check_clock.py) samples the apparent altitude every minute and interpolates between the samples on either side of the crossing. It also checks that the Sun crosses 6° below the horizon within 15 seconds of each predicted civil twilight boundary.

![AstroScope versus Astropy 8.0.3. Absolute entry differences for M39, M31, M81 and M51 were 0.224, 0.223, 0.885 and 0.501 seconds respectively.](figures/06-clock.jpg)

The four differences were all under a second. I would happily trade a few of those decimal places for a more accurate measurement of the ceiling.

But look at M81. On 25 October the planner admitted the galaxy at **01:56:27 CEST**. Civil dawn came at **06:11:02 CET**. Subtract the numbers on the clock and you get 4 hours, 14 minutes and 35 seconds.

In Italy that morning, three o’clock became two o’clock again. Both occurrences of 02:30 were perfectly good opportunities to collect light. Convert the two endpoints to UTC and you get **5 hours, 14 minutes and 35 seconds**. I had asked the model to deal with daylight saving time. This was the test that made the requirement mean something to me.

## What fits in the frame?

There’s a catch in my Pleiades example. I deliberately checked a single field. The catalogue gives the cluster a diameter of 110 arcminutes. My camera’s short side spans 108. I can have an excellent view of the centre and still be two arcminutes short of the composition I asked for.

For a square 110-arcminute request, AstroScope’s simple grid estimate needs one column and two rows. With 10% overlap, those rows span 3.42°. The planner has to check that larger patch of sky all over again. The rows are [planning equivalents](https://github.com/popoloni/astropy/blob/47c23cff7dbeed5e2bd6671f9bea352dfefdf022/documentation/INSTRUMENTS.md). Vaonis controls the actual sweep.

![Three steps in AstroScope 1.4.2. Choose a saved tripod position, inspect the shape of the opening and review the sequence of exposures for the night.](figures/07-planning.jpg)

Then there is the light of Milan. I keep the Bortle estimate of sky brightness with the site. I can choose a filter, including a narrowband one, and leave the gain at its default unless the camera lets me adjust it. The [exposure calculation](https://github.com/popoloni/astropy/blob/47c23cff7dbeed5e2bd6671f9bea352dfefdf022/documentation/EXPOSURE.md) follows the Moon through each available interval. A calculation that agrees with [Astropy’s CCD equation](https://docs.astropy.org/en/stable/api/astropy.stats.signal_to_noise_oir_ccd.html) can still be optimistic about the brightness of my sky. I can refine it with actual exposures.

I also wanted a test I could do simply by looking at the screen. On the [same December night](https://github.com/popoloni/astropy/blob/47c23cff7dbeed5e2bd6671f9bea352dfefdf022/documentation/TESTING_VERIFICATION_SUMMARY.md), the Milan example gives me 57 rows of targets and groups with the Passenger. Switch to the Mini in Alt/Az and I get 83.

In [version 1.4.2](https://github.com/popoloni/astropy/pull/17) I can save two tripod positions on the same balcony, or two balconies at the same address. Each can have its own obstructions for a particular telescope and mount. I can finally give a name to those ten centimetres.

## The first screen I asked for

Of all the specifications I sent to ChatGPT, one sounds almost perverse after all that work on choosing targets.

*“Open default on sky showing tonight sky, no object selected.”*

I wanted to open the app in Milan, with my Vespera selected, and look around. There would be time to sort objects by when they first became visible, pick one, inspect its altitude curve and put together a schedule. I wanted a moment first to see what was up there.

![The back of the Sansoni edition, with the original question about Mercury and the two words I would add today.](figures/08-question.jpg)

[AstroScope, Balcony Edition](https://popoloni.github.io/astropy/) is free to download. On an iPhone or iPad its Python code serves the interface locally inside Pythonista 3.4 or Juno 5. There are no extra packages to install. The [illustrated guide](https://popoloni.github.io/astropy/downloads/AstroScope-Guide-1.4.2.pdf) walks through the setup. The telescope’s own app still does the pointing and photography. I’ve also put the [article files and both experiments](https://github.com/popoloni/articles/tree/main/Medium/261219_AstroScope_Balcony) online.

Looking again at the front and back of that book, I realise the word that stayed with me all these years was *pratica*. Practical. You do the arithmetic. Then you go outside and see.

## The blue between the stars

On the map at the beginning of this story, I can cover the little circle marked M45 with the tip of my finger. Here are the Pleiades as I photographed them.

![The Pleiades (M45), surrounded by wisps of blue light. Photograph by Enrico Papalini.](figures/09-pleiades.jpg)

I’ve spent a great deal of time working out exactly where the centre of M45 is. And yet, when I look at my photograph, what holds my eye is the blue between the stars.

I’m writing this with a lump in my throat. I wish I could show that boy the iPad. I think he’d spend a minute or two working out how on earth we’d managed to get all those stars onto a piece of glass.

Then we’d take it straight out onto the balcony.

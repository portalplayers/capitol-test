#!/usr/bin/env python3
"""Builds the Concept C multi-page site for The Capitol Theatre into ./out"""
import os, html, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seasons
HERE = os.path.dirname(os.path.abspath(__file__))
# Pages are written to the repository root (one level up from src/).
OUT = os.environ.get('SITE_OUT', os.path.dirname(HERE))
# Test site: hide from search engines. Set NOINDEX=0 for the live site.
NOINDEX = os.environ.get('NOINDEX', '1') != '0'
ROBOTS_META = '\n<meta name="robots" content="noindex, nofollow">' if NOINDEX else ''
# Live site only: public address, and the folder on the server it is uploaded to
# ("/" normally; "/new/" for the pre-launch test copy).
SITE_URL = 'https://atthecapitol.org/'
SITE_BASE = os.environ.get('SITE_BASE', '/')

E = html.escape

# ------------------------------------------------------------------ data
# Marquee sponsors: (name, logo, website or '', logo already has its own frame)
# Add a sponsor here and it appears in the footer, on the sponsor page and spaced through the Past Seasons list.
SPONSORS = [
    ('Alberni District Co-op', 'img/sponsor-coop.png', 'https://www.albernico-op.crs/sites/alberni/', False),
    ('DBA Metal Art', 'img/sponsor-dba.png', 'https://dbasilencing.ca', False),
    ('Graphics Factory Printing &amp; Signs', 'img/sponsor-graphics-factory.png', 'https://www.thegraphicsfactory.com', True),
    ('PWA Publishing', 'img/sponsor-pwa.png', 'https://www.pwapublishing.com', True),
    ('Tim Pley &amp; Associates', 'img/sponsor-tpa.png', 'https://timpley.ca', False),
]
THUNDERTIX = 'https://portalplayersdramaticsociety.thundertix.com'

def sponsor_row_balanced():
    """Footer sponsor row: the middle logo sits on the centre line; the logos either side are spaced evenly between it and the end logos."""
    logos = [sponsor_logo(x) for x in SPONSORS]
    if len(logos) % 2 == 0 or len(logos) < 3:
        return f'<div class="sb-row">{"".join(logos)}</div>'
    m = len(logos) // 2
    return (f'<div class="sb-row sb-bal"><div class="sb-half">{"".join(logos[:m])}<span></span></div>'
            f'{logos[m]}<div class="sb-half"><span></span>{"".join(logos[m+1:])}</div></div>')

def sponsor_logo(sp, cls='sp-logo'):
    name,img,url,flush=sp
    c=cls+(' flush' if flush else '')
    im=f'<img src="{img}" alt="{name}" loading="lazy">'
    return f'<a class="{c}" href="{url}" target="_blank" rel="noopener">{im}</a>' if url else f'<span class="{c}">{im}</span>'

SEASON_URL = THUNDERTIX + '/packages'
MEMBER_URL = THUNDERTIX + '/memberships/89'
GIFT_URL = THUNDERTIX + '/gift_certificates'
# Mailchimp signup form (same list as the old WordPress site's embedded form)
NEWS_URL = 'https://atthecapitol.us11.list-manage.com/subscribe/post?u=fc77e98ede9555f232ab4d968&amp;id=cce2b8cf41&amp;f_id=00a42fe0f0'
# Mailchimp's anti-spam field: must stay empty and hidden from people
NEWS_TRAP = '<div style="position:absolute;left:-5000px" aria-hidden="true"><input type="text" name="b_fc77e98ede9555f232ab4d968_cce2b8cf41" tabindex="-1" value=""></div>'
GCAL_URL = 'https://www.google.com/calendar/embed?src=dvpj1nslv2p13dk1gnjc5aslg8%40group.calendar.google.com&ctz=America/Vancouver'
MAP_URL = 'https://www.google.com/maps/search/?api=1&query=4904+Argyle+Street+Port+Alberni+BC'

# Current audition call (set AUDITIONS = False when they're over)
AUDITIONS = False
AUD_MAIL = '<a href="mailto:dienatyne@gmail.com?subject=Audition%20booking%3A%20Lips%20Together%2C%20Teeth%20Apart">dienatyne@gmail.com</a>'

EVENTS = [
    dict(slug='improv-comedy-rumble', start='2026-10-23', end='2026-10-23', kind='live', mon='Oct', day='23', range='Fri · 7:30 PM',
         long='Friday, October 23, 2026', time='7:30 PM', title='Improv Comedy Rumble',
         presenter='The Comedy Department', img='img/improv-rumble.jpg', thumb='',
         alt='The Comedy Department presents Improv Comedy Rumble',
         meta='Presented by The Comedy Department · "Whose Line Is It Anyway? meets the Thunderdome"',
         price='See ticket site', tix='https://www.thecomedydepartment.com/shows/port-alberni-bc-oct-23-2026/', tixvia='The Comedy Department',
         blurb=['No script. No rules. All comedy. Three improvisers go head to head in a comedy showdown the poster sums up as "Whose Line Is It Anyway? meets the Thunderdome."',
                'The Comedy Department performers have been seen with The Second City, Just for Laughs, CBC and Netflix.'],
         age=''),
    dict(slug='killer-bands-from-outer-space', price_num='15', start='2026-10-25', end='2026-10-25', kind='live', mon='Oct', day='25', range='Sun · 6:00 PM',
         long='Sunday, October 25, 2026', time='6:00 PM', title='Killer Bands from Outer Space',
         presenter='Punks On Port', img='img/punks-on-port.jpg', thumb='',
         alt='Punks On Port presents Killer Bands from Outer Space',
         meta='Presented by Punks On Port · Error=Human, The Fomites, Upstairs Neighbours, 0-1=2 · Halloween costume contest · Minors with a guardian',
         price='$15', tix=THUNDERTIX + '/events/272775', tixvia='ThunderTix',
         blurb=["Halloween's so nice you might as well do it twice. Punks On Port brings the wildest Halloween show in town: a multi-genre spectacle with a three-tier costume contest for Boils, Ghouls and Bands. So dress up!",
                'On the bill: Error=Human (industrial experimental, Port Alberni), The Fomites (horror and skate punk, Vancouver), Upstairs Neighbours (all-gal alt rock, Port Alberni), and 0-1=2, a tribute to Vancouver Island legends NoMeansNo, making their hometown debut.'],
         age='Minors welcome with a parent or guardian'),
    dict(slug='dreams-arrival', start='2026-11-07', end='2026-11-07', kind='live', mon='Nov', day='7', range='Sat · 7:30 PM',
         long='Saturday, November 7, 2026', time='7:30 – 9:30 PM', title='Dreams ~ Arrival',
         presenter='BMR Entertainment', img='img/dreams-arrival.webp', thumb='wide',
         alt='BMR Entertainment presents Dreams, the ultimate tribute to Fleetwood Mac, and Arrival, Canada\'s tribute to ABBA',
         meta='Presented by BMR Entertainment · Fleetwood Mac &amp; ABBA tribute concert',
         price='See Eventbrite', tix='https://www.eventbrite.ca/e/fleetwood-mac-abba-tribute-concert-with-dreams-arrival-port-alberni-tickets-1999981580746', tixvia='Eventbrite',
         blurb=['Dreams brings the songs of Fleetwood Mac and Arrival brings the hits of ABBA, back to back on one stage. A night of nostalgia, big harmonies and singalongs.',
                'The show runs about two hours.'],
         age=''),
    dict(slug='pen-pals', price_num='30', video='bhnsAKI2g7M', donation_photo=('img/pen-pals-donation', 'Alberni Valley Breast Connections receives a $1,350 donation from Portal Players Dramatic Society after the <em>Pen Pals</em> opening night fundraiser on November 13. Left to right: <em>Pen Pals</em> director Brent Ronning, AVBC Vice Chair Leslie Fox, AVBC Chair Carrie Nahorney and PPDS President Liane Fitzpatrick.'),
         video2=('cAnFxITqcT0', 'What audiences are saying about <em>Pen Pals</em>', 'Opening night reviews'),
         team_photo=('img/pen-pals-team', 'The <em>Pen Pals</em> production team enjoying a light moment on the set. Back row, left to right: Joshua Zado, Marina Connah, August Prendergast, Ojas Cats. Front row: Mary-Ann McGrath, Diena Tyne and Janet Deakin.'), start='2026-11-13', end='2026-11-28',
         perfs=['2026-11-13', '2026-11-14', '2026-11-20', '2026-11-21', '2026-11-27', '2026-11-28'], kind='pp', mon='Nov', day='13', range='to Nov 28',
         long='Fridays &amp; Saturdays, November 13–14, 20–21 &amp; 27–28, 2026', time='7:30 PM (box office opens 6:30 PM)', title='Pen Pals',
         presenter='Portal Players Dramatic Society', img='img/pen-pals.jpg', thumb='',
         alt='Pen Pals Canadian premiere poster: two women writing letters, with airmail envelopes from Newark and Sheffield',
         meta='Canadian premiere · By Michael Griffo · 7:30 PM · $30 per person', price='All seats $30 per person', tix=THUNDERTIX + '/events/266891', tixvia='ThunderTix',
         blurb=['<strong>Pen Pals</strong> by Michael Griffo: the <strong>Canadian premiere</strong>.',
                'Pen Pals is the extraordinary story of two friends that unfolds over decades.',
                "Bernie and Mags live in two different countries. They've never met, and yet they're best friends, because they've been pen pals for over fifty years. Since they were teenagers, they've shared every aspect of their lives with each other: the trivial bits, the most intimate details, all the happiness, all the heartache. They've told each other things they wouldn't dare tell another soul. Even though Bernie lives in New Jersey and Mags is from England, the women are closer to each other than anyone else in the world.",
                '<strong>Come witness the journey of their lifetime. In their own words.</strong>',
                '<strong>Written by</strong> Michael Griffo · <strong>Directed by</strong> Brent Ronning · <strong>Produced by</strong> Liane Fitzpatrick · <strong>Starring</strong> Katherine Hooton &amp; Alexandra Reynolds',
                '<em>Pen Pals is presented through special arrangement with Theatrical Rights Worldwide.</em>'], age=''),
    dict(slug='christmas-crisis', extra_html='<div class="sf-video"><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/NEW0hRT1OXc?rel=0&amp;playsinline=1&amp;modestbranding=1" title="Christmas Crisis at the Capitol video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div><div class="sf-video"><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/WGq32LUJ4sM?rel=0&amp;playsinline=1&amp;modestbranding=1" title="Christmas Crisis at the Capitol video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div>', start='2026-12-11', end='2026-12-20', season=False,
         perfs=['2026-12-11', '2026-12-12', '2026-12-13', '2026-12-18', '2026-12-19', '2026-12-20'],
         kind='pp', mon='Dec', day='11', range='to Dec 20',
         long='December 11, 12, 13, 18, 19 &amp; 20, 2026', time='7:00 PM (box office opens 6:00 PM)', title='Christmas Crisis at the Capitol',
         presenter='Portal Players Dramatic Society', img='img/christmas-crisis-poster-b.jpg', list_img='img/christmas-crisis.webp', list_thumb='', poster_link='img/christmas-crisis-poster-b-750.jpg', share='img/christmas-crisis-share-b.jpg', thumb='wide',
         alt='Christmas Crisis at the Capitol poster: carollers outside the Capitol Theatre, decked out for Christmas',
         meta='Fridays to Sundays, December 11–13 &amp; 18–20 · 7:00 PM · Adults (13+) $20, children (over 2) $10', price='Adults (ages 13+) $20 · Children (over 2) $10', tix=THUNDERTIX + '/events/273722/performances', tixvia='ThunderTix',
         blurb=["<strong>Santa's Toy Shop runs on Port Alberni cheer, and the Cheer Meter just hit zero.</strong>",
                "W-XMAS is broadcasting live from the Capitol Theatre, and there's a small problem: the Capitol is the backup power grid for Santa's Toy Shop. If Port Alberni doesn't sing, the teddy bears go unstuffed. Add a lost reindeer, a Grandma flattened on Argyle Street (her donuts didn't make it), an elf missing his front teeth, and a snowman melting in a theatre with no air conditioning. Only one thing can save Christmas, and it's you. Bring the kids, bring your voice, and bring your best reindeer nose.",
                '<strong>Written and directed by</strong> Liane Fitzpatrick · A family show with carolling, great for all ages',
                'Shows at 7:00 PM; the box office opens at 6:00 PM. Tickets are on sale now online through ThunderTix, or at the box office.'],
         age=''),
    dict(slug='photos-with-santa', extra_html='<div class="sf-video"><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/rvhcwTzpJag?rel=0&amp;playsinline=1&amp;modestbranding=1" title="Photos with Santa at the Capitol video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div>', start='2026-12-12', end='2026-12-20', season=False, no_tix=True,
         perfs=['2026-12-12', '2026-12-13', '2026-12-19', '2026-12-20'],
         kind='pp', mon='Dec', day='12', range='to Dec 20',
         long='Saturdays &amp; Sundays, December 12, 13, 19 &amp; 20, 2026', time='11:00 AM – 3:00 PM', title='Photos with Santa',
         presenter='Portal Players Dramatic Society', by='A Portal Players Dramatic Society fundraiser',
         img='img/santa-photos-2026-poster.jpg', list_img='img/santa-photos-2026-crop.jpg', list_thumb='', poster_link='img/santa-photos-2026-650.jpg', share='img/santa-photos-2026-crop.jpg', thumb='wide',
         alt='Photos with Santa at the Capitol Theatre poster: Santa in a gold armchair beside a Christmas tree, with a smiling child on his knee',
         meta='Saturdays &amp; Sundays, December 12–13 &amp; 19–20 · 11:00 AM – 3:00 PM · By donation, pay what you can', price='By donation · pay what you can',
         tix='', tixvia='',
         blurb=['<strong>Santa is coming to The Capitol Theatre.</strong>',
                'Bring the kids (and the grandkids, and the dog in the ugly sweater) for a visit with Santa on our historic 1936 stage, all decked out for the holidays. Photos with Santa is an annual fundraiser for Portal Players.',
                '<strong>Saturdays and Sundays, December 12, 13, 19 and 20, from 11:00 AM to 3:00 PM.</strong> No tickets or appointments needed; just drop in.',
                '<strong>Admission is by donation:</strong> pay what you can. <strong>Bring your own camera!</strong>'],
         age='All ages'),
    dict(slug='snowed-in-comedy-tour', price_num='55', start='2027-01-18', end='2027-01-18', kind='live', mon='Jan', day='18', range='Mon · 7:30 PM',
         long='Monday, January 18, 2027', time='7:30 PM', title='Snowed In Comedy Tour',
         presenter='Snowed In Comedy Tour', img='img/snowed-in-comedy-tour.jpg', hero_img='img/snowed-in-comedy-tour.jpg', skip_hero=True, thumb='',
         alt='Snowed In Comedy Tour poster: comedians Dan Quinn, Pete Zedlacher, Paul Myrehaug and Erica Sigurdson with microphones on a blue-lit stage',
         meta='Stand-up from Dan Quinn, Paul Myrehaug, Pete Zedlacher &amp; Erica Sigurdson · 7:30 PM · $55 · Almost sold out',
         price='$55 · almost sold out', tix='https://www.jumpcomedy.com/e/port-alberni', tixvia='Jump Comedy',
         blurb=['<strong>The Snowed In Comedy Tour is back, with a brand new show.</strong> Four of Canada&rsquo;s top stand-up comedians share one stage at The Capitol Theatre for one night only.',
                'Now 18 years old, Snowed In has grown into Canada&rsquo;s biggest comedy tour, and the jokes are new every time around. A Monday in January has never had so much going for it.'],
         lineup=[
                 ('img/snowed-in-dan-quinn.jpg', 'Dan Quinn', 'Founder of the tour and winner of the Canadian Comedy Competition at Just for Laughs. Has opened for Russell Peters and Rob Schneider.'),
                 ('img/snowed-in-paul-myrehaug.jpg', 'Paul Myrehaug', 'Winner of the $25,000 Great Canadian Laugh Off, seen at Just for Laughs and on CBC&rsquo;s <em>The Debaters</em> and <em>Comedy Now</em>.'),
                 ('img/snowed-in-pete-zedlacher.jpg', 'Pete Zedlacher', 'Six-time Canadian Comedy Award nominee for Best Male Stand-Up, winner of SiriusXM&rsquo;s Top Comic and eight-time Just for Laughs performer.'),
                 ('img/snowed-in-erica-sigurdson.jpg', 'Erica Sigurdson', 'More than 80 appearances on CBC&rsquo;s <em>The Debaters</em>, plus the Just for Laughs, Winnipeg and Halifax comedy festivals.')],
         age=''),
    dict(slug='golden-anniversaries', price_num='30', start='2027-02-04', end='2027-02-20',
         perfs=['2027-02-04', '2027-02-05', '2027-02-11', '2027-02-12', '2027-02-13 14:00', '2027-02-13', '2027-02-18', '2027-02-19', '2027-02-20'], kind='pp', mon='Feb', day='4', range='to Feb 20',
         long='February 4, 5, 11, 12, 13, 18, 19 &amp; 20, 2027', long_html='February 4, 5, 11, 12, <span class="t-mat">13 (matinee &amp; evening)</span>, 18, 19 &amp; 20, 2027', time='7:30 PM evenings<span class="t-note">Saturday, February 13:<br>2:00 PM matinee <em>and</em> 7:30 PM evening</span>', title='The Golden Anniversaries',
         presenter='Portal Players Dramatic Society', img='img/season-pass.jpg', thumb='crop c2', hero_img='img/golden-anniversaries.jpg',
         alt='The Golden Anniversaries artwork: a cake topped with a gold 50',
         meta='A comedy-drama about marriage, memory and long-term love · 7:30 PM, plus a <strong>2:00 PM matinee on Saturday, February 13</strong> (two shows that day) · $30 per person', price='$30 per person', tix=THUNDERTIX + '/events/266892', tixvia='ThunderTix',
         blurb=['<strong>Two people, one cottage, fifty years.</strong>',
                "Every year since they were married, Glen and Sandy Golden have been celebrating their wedding anniversary by coming to the same cottage on the lake for an annual weekend of quiet romance. And this year marks a major milestone: 50 years of wedded bliss. Well, mostly bliss&hellip; A week before the play begins, Sandy cancelled their big anniversary party and kicked Glen to the curb. And now, he wants to talk.",
                'Set over the course of one evening, as well as the past fifty years, the Goldens remember the good, the bad and the ugly of spending half a century together, and grapple with what comes next.',
                '<em>The Golden Anniversaries</em> is a comedy-drama about marriage, memory and long-term love.',
                '<strong>Written by</strong> Mark Crawford · <strong>Directed by</strong> Peter Wienold · <strong>Starring</strong> Liane Fitzpatrick &amp; Drew Waveryn',
                '<em>The Golden Anniversaries is produced by permission of the Playwright and Marquis Literary (Colin Rivers). <a href="https://www.MQlit.ca">www.MQlit.ca</a>.</em>'], age=''),
    dict(slug='comic-strippers', start='2027-02-06', end='2027-02-06', kind='live', mon='Feb', day='6', range='Sat',
         long='Saturday, February 6, 2027', time='7:30 – 9:30 PM', title='The Comic Strippers',
         presenter='The Roman Empire Production Corporation', img='img/comic-strippers.jpg', thumb='wide',
         alt='The Comic Strippers: a male stripper parody and improv comedy show',
         meta='Presented by The Roman Empire Production Corporation · A male stripper parody &amp; improv comedy show · 7:30 PM · 19+ only', price='See Eventbrite',
         tix='https://www.eventbrite.ca/e/the-comic-strippers-port-alberni-19only-tickets-2001900965678', tixvia='Eventbrite',
         blurb=["A male stripper parody and improv comedy show. Improv comedians play a fictitious male stripper troupe whose routines are gloriously unsexy, banter with the crowd and build scenes from audience suggestions.",
                'Winner of a Canadian Comedy Award for Best Live Production. Fun for all genders.',
                'The show runs about two hours.'],
         age='19+ only'),
    dict(slug='wes-barker-mostly-magic', start='2027-02-27', end='2027-02-27', kind='live', mon='Feb', day='27', range='Sat',
         long='Saturday, February 27, 2027', time='7:30 – 9:15 PM', title='Wes Barker Live: Mostly Magic &amp; Big Laughs',
         presenter='Wes Barker | Stunt Magician', img='img/wes-barker-mostly-magic.jpg', thumb='wide',
         alt='Mostly Magic: comedy magician Wes Barker leaps in front of a red curtain as playing cards fly around him',
         meta='Presented by Wes Barker | Stunt Magician · Comedy magic · 7:30 PM · 18+', price='Early bird $40 (limited, until January 1) · Regular $45 · plus fees',
         tix='https://www.eventbrite.ca/e/port-alberni-wes-barker-live-mostly-magic-big-laughs-tickets-2004843154845', tixvia='Eventbrite',
         blurb=['Canadian comedy magician Wes Barker brings his live tour, <em>Mostly Magic</em>, to The Capitol Theatre for one night only: a high-energy theatre show that blends big laughs with jaw-dropping magic, mind reading, stunts and plenty of audience volunteers.',
                'Wes has fooled Penn &amp; Teller on <em>Fool Us</em>, appeared on <em>America&rsquo;s Got Talent</em>, Just For Laughs, <em>Big Trick Energy</em> and <em>Ellen</em>, and his clips have more than two billion views online.',
                'The show runs about an hour and 45 minutes. Recommended for ages 18 and over (mature content and language).'],
         age='18+ (mature content and language)'),
    dict(slug='hip-experience', start='2027-05-08', end='2027-05-08', kind='live', mon='May', day='8', range='Sat · 7:30 PM',
         long='Saturday, May 8, 2027', time='7:30 – 9:30 PM', title='The Hip Experience',
         presenter='BMR Entertainment', img='img/hip-experience.jpg', thumb='wide',
         alt='The Hip Experience, Canada’s premier celebration of The Tragically Hip: the frontman in a silver suit and black hat, singing into a microphone. May 8th, Port Alberni, Capitol Theatre',
         meta='Presented by BMR Entertainment · Canada’s premier celebration of The Tragically Hip · 7:30 PM · $44.95 to $49.95',
         price='$44.95 to $49.95', tix='https://www.eventbrite.ca/e/hip-experience-canadas-premier-tragically-hip-celebration-port-alberni-tickets-2007435389288?aff=oddtdtcreator', tixvia='Eventbrite',
         blurb=['<strong>Port Alberni, get ready to sing along.</strong> The Hip Experience, Canada’s premier celebration of The Tragically Hip, brings its 2027 Canadian tour to The Capitol Theatre for a night of true Canadian anthems.',
                'Hailing from Toronto and led by frontman Derek Lathrop, the band is dedicated to faithfully recreating the live sound and energy of The Tragically Hip. Known for their meticulous attention to detail, they deliver note-for-note renditions with a high-energy stage presence all their own.',
                'The show runs about two hours.'],
         age=''),
    dict(slug='travis-bernhardt', start='2027-05-29', end='2027-05-29', kind='live', mon='May', day='29', range='Sat',
         long='Saturday, May 29, 2027', time='Time to be announced', title='Travis Bernhardt: Magic',
         presenter='Travis Bernhardt', img='img/travis-bernhardt.jpg', thumb='wide',
         alt='Travis Bernhardt, magic, Saturday May 29, 2027: details and tickets coming soon',
         meta='Presented by Travis Bernhardt · Magic from a Vancouver magician · Details and tickets coming soon', price='Details to come',
         tix='', tixvia='',
         blurb=['Vancouver magician <strong>Travis Bernhardt</strong> brings his stage show to The Capitol Theatre. Travis started out as a street performer before moving indoors, winning festival awards across Canada and the respect of Canadian theatre critics.',
                'Behind the scenes, he has worked as a magic consultant and technical advisor on film and television, including Disney&rsquo;s <em>Descendants: Wicked Wonderland</em>, <em>The Good Doctor</em>, <em>When Calls the Heart</em>, <em>Lucifer</em>, <em>Psych</em> and Netflix&rsquo;s <em>Avatar: The Last Airbender</em>, and he co-wrote the memoir <em>AbracaDumbass</em> with fellow magician Wes Barker.',
                'Show time, ticket prices and how to buy will be posted here soon. <a href="https://travisbernhardt.com/">Visit Travis&rsquo;s website →</a>'],
         age=''),
    dict(slug='lips-together-teeth-apart', price_num='30', start='2027-04-15', end='2027-05-01',
         perfs=['2027-04-15', '2027-04-16', '2027-04-17', '2027-04-22', '2027-04-23', '2027-04-24', '2027-04-29', '2027-04-30', '2027-05-01'], kind='pp', mon='Apr', day='15', range='to May 1',
         long='Thursdays to Saturdays, April 15–17, 22–24 &amp; April 29 – May 1, 2027', time='7:30 PM', title='Lips Together, Teeth Apart',
         presenter='Portal Players Dramatic Society', img='img/season-pass.jpg', thumb='crop c3',
         alt='Lips Together, Teeth Apart artwork: two stacked teacups',
         meta='7:30 PM · $30 per person', price='$30 per person', tix=THUNDERTIX + '/events/271202', tixvia='ThunderTix',
         blurb=["A gay community on Fire Island provides an unlikely setting for two straight couples, discovered lounging poolside and staring out to sea. Sally, married to Sam, a New Jersey contractor, has inherited the house from her brother, who died of AIDS. Sam's hyperkinetic sister Chloe and her smug, aristocratic husband John have come out for the Fourth of July weekend.",
                "Through monologues unheard by the others, the characters reveal a desperate sense of individual isolation. The only people these four find more alien are the gay men partying in the houses on either side of them. As they divert themselves from their own mortality with food, cocktails, The New York Times crossword, fireworks, charades and biting jabs at each other and the boys next door, Sally and Sam and John and Chloe find little to celebrate about themselves or their country on its birthday.",
                '<strong>Written by</strong> Terrence McNally · <strong>Directed by</strong> Diena Tyne', ('<strong>Auditions:</strong> December 7, 8 and 10, 2026, 7 to 9 pm. Email ' + AUD_MAIL + ' to book your audition date and time; details on what to prepare will be sent by email. <a href="get-involved.html#auditions">Audition details →</a>' if AUDITIONS else '<strong>Cast to be announced.</strong> Sign up for our newsletter at the bottom of this page to hear first.'),
                '<em>LIPS TOGETHER, TEETH APART is presented by special arrangement with Broadway Licensing, LLC, servicing the Dramatists Play Service collection. (<a href="https://www.dramatists.com">dramatists.com</a>)</em>'], age=''),
    dict(slug='funny-as-puck', price_num='38', start='2027-07-24', end='2027-07-24', kind='live', mon='Jul', day='24', range='Sat · 8:00 PM',
         long='Saturday, July 24, 2027', time='8:00 PM', title='Funny as Puck!',
         presenter='Brian Patafie', img='img/funny-as-puck.jpg', thumb='',
         alt='Funny as Puck! with Brian Patafie, Comedy’s Original Enter-Trainer, Saturday, July 24, 2027 at The Capitol Theatre',
         meta='Presented by Brian Patafie · Four stand-up headliners in a 90-minute show · 8:00 PM · $38, seniors &amp; military $27',
         price='$38 · Seniors &amp; military $27 · taxes and fees included', tix='https://tprowest.ticketpro.ca/en/pages/1706352208', tixvia='Ticketpro',
         blurb=['Former NHL Calgary Flames athletic trainer turned stand-up comedian Brian Patafie wraps up his “Funny as Puck Cross Canada Tour, eh” right here at The Capitol Theatre. The tour opens in Charlottetown, PEI in April and ends in Port Alberni on Saturday, July 24.',
                'Brian has picked some of North America’s funniest stand-up comedians to join him on the road. This show features four headliners in a 90-minute set built for laughs from start to finish.',
                'Known as “Comedy’s Original Enter-Trainer,” Brian has been playing to comedy fans across North America and the United Kingdom since May 2021, and he guarantees his 2027 show will make you laugh your ICE OFF! Expect stories of a dysfunctional upbringing in a military home, becoming a new dad well into his forties, and hockey tales blended into an outrageous stand-up routine.',
                'Advance tickets are on Ticketpro: $38, or $27 for seniors and military, taxes and service fees included. Tickets will also be sold at the door on the night of the show. More about Brian at <a href="https://brianpatafie.com/">brianpatafie.com</a>.'],
         age=''),
]

# ---- what's upcoming vs over. An event moves to "Previous events" the day after its last performance
# (Pacific time). BUILD_DATE=YYYY-MM-DD overrides "today" for testing.
import datetime as _dt
try:
    from zoneinfo import ZoneInfo
    TODAY = _dt.datetime.now(ZoneInfo('America/Vancouver')).date()
except Exception:
    TODAY = (_dt.datetime.utcnow() - _dt.timedelta(hours=8)).date()
if os.environ.get('BUILD_DATE'):
    TODAY = _dt.date.fromisoformat(os.environ['BUILD_DATE'])
for _e in EVENTS:
    _e['start_d'] = _dt.date.fromisoformat(_e['start']); _e['end_d'] = _dt.date.fromisoformat(_e['end'])
    _e['perf_d'] = [_dt.date.fromisoformat(x[:10]) for x in _e.get('perfs', [])]
    _e['perf_t'] = [(_dt.time.fromisoformat(x[11:]) if len(x) > 10 else None) for x in _e.get('perfs', [])]
EVENTS.sort(key=lambda e: e['start_d'])

# Pen Pals opening-night fundraiser for Alberni Valley Breast Connections (Friday, November 13, 2026).
# Everything about it drops off on the first nightly rebuild after opening night.
PP_FUND = TODAY <= _dt.date(2026, 11, 13)
if PP_FUND:
    for _e in EVENTS:
        if _e['slug'] == 'pen-pals':
            _e['meta'] += ' · <strong>Opening night, Friday, November 13, is a fundraiser for Alberni Valley Breast Connections</strong>'
            _e['blurb'].insert(1, '<strong>Opening night is a fundraiser.</strong> Our Friday, November 13 opening is a fundraiser for <strong>Alberni Valley Breast Connections</strong>, a local, volunteer-driven non-profit that supports people in the Alberni Valley affected by breast cancer through practical help, information and a caring community. Support a great local non-profit and see a show with heart. Doors open at 6:30 pm, curtain at 7:30 pm; all seats $30.')
PP_FUND_BLOCK = ('''<div class="pv-fund">
      <a class="pf-poster" href="img/pen-pals-fundraiser-750.jpg" target="_blank" title="Open the opening-night fundraiser poster"><img src="img/pen-pals-fundraiser-700.jpg" alt="Pen Pals opening night fundraiser for Alberni Valley Breast Connections poster, Friday, November 13, 2026" width="700" height="1050" loading="lazy"></a>
      <div class="pf-text">
        <div class="eyebrow">Opening night · Friday, November 13</div>
        <h3>Opening Night Fundraiser for Alberni Valley Breast Connections</h3>
        <p>Our <em>Pen Pals</em> opening night is a fundraiser for Alberni Valley Breast Connections, a local, volunteer-driven non-profit that supports people in the Alberni Valley affected by breast cancer through practical help, information and a caring community. Breast Connections:</p>
        <ul>
          <li>Provides financial assistance for treatment-related costs</li>
          <li>Offers information and local resources</li>
          <li>Creates connection and support for patients and their families</li>
        </ul>
        <p class="pf-tag">Support a great local non-profit and see a show with heart.</p>
        <p class="pf-when"><strong>Friday, November 13, 2026</strong><br>Doors open 6:30 pm · Curtain at 7:30 pm · All seats $30</p>
        {btn}
      </div>
    </div>
    <script>(function(){  /* poster height = text height (small heading to the bottom of the ticket button) */
      var f=document.currentScript.previousElementSibling, img=f.querySelector('.pf-poster img'), t=f.querySelector('.pf-text');
      function fit(){ img.style.width='';img.style.height='';
        if(f.classList.contains('pf-stack')||getComputedStyle(f).gridTemplateColumns.split(' ').length<2) return;
        var max=Math.round(f.clientWidth*0.38);      /* never wider than 38% of the card, so it can't run away on narrow screens */
        for(var i=0;i<5;i++){var w=Math.min(max,Math.round(t.offsetHeight*2/3)); img.style.width=w+'px'; img.style.height=Math.round(w*1.5)+'px';} }
      fit(); addEventListener('resize',fit); addEventListener('load',fit); if(document.fonts)document.fonts.ready.then(fit);
    })();</script>''' if PP_FUND else '')
UPCOMING = [e for e in EVENTS if e['end_d'] >= TODAY]
SEASON_START = _dt.date(TODAY.year if TODAY.month >= 9 else TODAY.year - 1, 9, 1)   # seasons run September to August
PAST = sorted([e for e in EVENTS if e['end_d'] < TODAY and e['end_d'] >= SEASON_START], key=lambda e: e['end_d'], reverse=True)

# ---- structured data (schema.org) so search engines understand the theatre, the society and each show
ADDRESS = {"@type": "PostalAddress", "streetAddress": "4904 Argyle Street", "addressLocality": "Port Alberni",
           "addressRegion": "BC", "postalCode": "V9Y 1V7", "addressCountry": "CA"}
THEATRE_LD = {"@context": "https://schema.org", "@type": "PerformingArtsTheater", "@id": SITE_URL + "#theatre",
              "name": "The Capitol Theatre", "alternateName": "Capitol Theatre Port Alberni", "url": SITE_URL,
              "telephone": "+1-250-723-1195", "email": "capitoltheatre@shaw.ca", "address": ADDRESS,
              "image": SITE_URL + "img/opening-day-1936.jpg", "logo": SITE_URL + "img/icon-512.png",
              "maximumAttendeeCapacity": 230, "foundingDate": "1936",
              "description": "Historic 1936 theatre in downtown Port Alberni, BC, owned and operated by Portal Players Dramatic Society.",
              "sameAs": ["https://www.facebook.com/CapitolTheatrePortAlberni", "https://www.instagram.com/at.the.capitol.theatre/",
                         "https://www.youtube.com/@PortalPlayers"]}
SOCIETY_LD = {"@context": "https://schema.org", "@type": "TheaterGroup", "@id": SITE_URL + "#portal-players",
              "name": "Portal Players Dramatic Society", "url": SITE_URL + "portal-players", "foundingDate": "1978",
              "address": ADDRESS, "logo": SITE_URL + "img/icon-512.png",
              "description": "Volunteer community theatre company of the Alberni Valley, a registered charity that owns and runs The Capitol Theatre.",
              "location": {"@id": SITE_URL + "#theatre"}}

def _plain(t):
    return html.unescape(re.sub(r'<[^>]+>', '', t)).strip()

def event_ld(ev):
    """One schema.org event per performance, with local start times."""
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo('America/Vancouver')
    except Exception:
        tz = None
    m = re.search(r'(\d{1,2}):(\d{2})\s*([AP])M', ev['time'])
    base_t = _dt.time((int(m.group(1)) % 12) + (12 if m.group(3) == 'P' else 0), int(m.group(2))) if m else None
    perfs = list(zip(ev['perf_d'], ev['perf_t'])) or [(ev['start_d'], None)]
    out = []
    for d, t in perfs:
        t = t or base_t
        start = _dt.datetime.combine(d, t, tzinfo=tz).isoformat() if t else d.isoformat()
        x = {"@context": "https://schema.org", "@type": "TheaterEvent" if ev['kind'] == 'pp' and not ev.get('no_tix') else "Event",
             "name": _plain(ev['title']), "startDate": start,
             "eventStatus": "https://schema.org/EventScheduled",
             "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
             "location": {"@type": "PerformingArtsTheater", "name": "The Capitol Theatre", "address": ADDRESS},
             "image": [SITE_URL + ev['img']], "url": SITE_URL + 'show-' + ev['slug'],
             "description": _plain(ev['blurb'][0])[:300],
             "organizer": ({"@id": SITE_URL + "#portal-players", "name": "Portal Players Dramatic Society", "@type": "TheaterGroup"}
                           if ev['kind'] == 'pp' else {"@type": "Organization", "name": _plain(ev['presenter'])})}
        if ev['kind'] == 'pp':
            x["performer"] = {"@type": "TheaterGroup", "name": "Portal Players Dramatic Society"}
        if ev['tix']:
            offer = {"@type": "Offer", "url": ev['tix'], "priceCurrency": "CAD", "availability": "https://schema.org/InStock"}
            if ev.get('price_num'): offer["price"] = offer_price = ev['price_num']
            x["offers"] = offer
        out.append(x)
    return out

def short_dates(ev):
    a, b = ev['start_d'], ev['end_d']
    if a == b: return f"{a.strftime('%b')} {a.day}, {a.year}"
    if a.month == b.month: return f"{a.strftime('%b')} {a.day}–{b.day}, {b.year}"
    return f"{a.strftime('%b')} {a.day} – {b.strftime('%b')} {b.day}, {b.year}"

def show_desc(ev):
    head = f"{_plain(ev['title'])}: {_plain(ev['long'])} at The Capitol Theatre in Port Alberni, BC. "
    rest = _plain(ev['blurb'][0])
    d = head + rest
    if len(d) > 160:
        d = d[:157].rsplit(' ', 1)[0].rstrip(',.;:') + '…'
    return d

NAV = [('whats-on.html', "What's On"), ('season.html', 'Our Season'), ('portal-players.html', 'Portal Players'),
       ('get-involved.html', 'Get Involved'), ('rentals.html', 'Rentals'), ('visit.html', 'Visit')]

# ------------------------------------------------------------------ extra css for inner pages
EXTRA_CSS = r"""
.prose ul.lineup{list-style:none;margin:16px 0 24px;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:22px 28px}
.lineup li{display:flex;gap:16px;align-items:flex-start;margin:0;padding:0}
.lineup li::before{content:none}
.lineup img{width:104px;height:104px;flex:none;object-fit:cover;border-radius:2px}
.lineup p{margin:4px 0 0;font-size:.95em;line-height:1.5}
@media(max-width:900px){.prose ul.lineup{grid-template-columns:1fr}}
.gift-c{background:var(--red);color:#fff;padding:44px 0}
.gift-c.gc-dark{background:var(--dark)}
.gift-c .wrap{display:grid;grid-template-columns:auto 1fr auto;gap:28px 44px;align-items:center}
.gift-c .eyebrow{color:#F3D9A4}
.gift-c h2{color:#fff;font-size:clamp(32px,4vw,46px);line-height:1.08;margin:8px 0 12px;text-wrap:balance}
.gift-c p{margin:0;font-size:18px;max-width:600px}
.gift-c .gc-terms{margin-top:10px;font-size:16px;font-weight:600;color:#F9E7C4}
.gc-card{background:var(--paper);color:var(--ink);padding:9px;border-radius:5px;transform:rotate(-4deg);box-shadow:0 14px 30px rgba(0,0,0,.35)}
.gc-in{border:2px dashed var(--red);border-radius:3px;padding:22px 24px;text-align:center}
.gc-in span{display:block}
.gc-in b{display:block;font-family:var(--serif);font-size:26px;line-height:1.1;margin:8px 0}
.gc-k{font-family:var(--display);font-weight:700;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--red)}
.gc-s{font-size:15px;font-style:italic;color:var(--ink-2)}
@media (max-width:1000px){.gift-c .wrap{grid-template-columns:auto 1fr}.gift-c .btn{grid-column:2;justify-self:start}}
@media (max-width:640px){.gift-c .wrap{grid-template-columns:1fr}.gc-card{justify-self:center}.gift-c .btn{grid-column:1;justify-self:stretch}}
.santa-call{padding:36px 0 8px}
.ccc-mini{background:#13213f;color:#f4ece0;border-top:4px solid var(--amber);border-bottom:4px solid var(--amber);padding:30px 0}
.ccm-grid{display:grid;grid-template-columns:380px minmax(0,1fr) auto;gap:32px;align-items:center}
.ccm-img{display:block;line-height:0;box-shadow:0 4px 14px rgba(0,0,0,.4);border:2px solid #e8b44a}
.ccm-img img{width:100%;height:auto;display:block}
.ccm-text .eyebrow{color:#e8b44a}
.ccm-text h2{font-size:clamp(26px,3vw,36px);margin:6px 0 12px;color:#fff;line-height:1.15}
.ccm-text p{margin:0;font-size:17px;line-height:1.55;color:#dfe5f1}
.ccm-btns{display:flex;flex-direction:column;gap:10px}
.ccm-btns .btn{text-align:center;white-space:nowrap}
@media (max-width:1000px){.ccm-grid{grid-template-columns:260px minmax(0,1fr)}.ccm-btns{grid-column:1/-1;flex-direction:row;flex-wrap:wrap}}
@media (max-width:520px){.ccm-grid{grid-template-columns:1fr}.ccm-img{max-width:320px}}
.ccc-full{background:radial-gradient(ellipse at 25% 20%,#1d3266 0%,#13213f 55%,#0b1328 100%);color:#f4ece0;padding:48px 0;border-top:4px solid #e8b44a;border-bottom:4px solid #e8b44a}
.ccf-video{max-width:860px;margin:0 auto 40px}
.ccf-video .eyebrow{color:#e8b44a;text-align:center;margin-bottom:10px}
.ccf-video .pv-frame{border:3px solid #e8b44a}
.ccf-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:40px;align-items:center}
.ccf-img{display:block;line-height:0;box-shadow:0 10px 30px rgba(0,0,0,.5);border:3px solid #e8b44a}
.ccf-img img{width:100%;height:auto;display:block}
.ccf-text .eyebrow{color:#e8b44a}
.ccf-text h2{font-size:clamp(30px,3.6vw,46px);line-height:1.1;margin:6px 0 14px;color:#fff}
.ccf-text p{font-size:17px;margin:0 0 12px;color:#dfe5f1}
.ccf-hook{font-family:var(--serif,Georgia,serif);font-style:italic;font-size:20px!important;color:#fff!important}
.ccf-when{border-left:4px solid #c8202b;padding-left:12px;font-size:18px!important;color:#fff!important}
.ccf-by{font-size:15px!important;color:#b9c3d8!important}
@media (max-width:860px){.ccf-grid{grid-template-columns:1fr;gap:24px}}
.promo-video{background:radial-gradient(ellipse at 30% 20%,#b3242c 0%,#8a161d 45%,#5c0d12 100%);color:#f4ece0;padding:44px 0;border-top:4px solid var(--amber);border-bottom:4px solid var(--amber)}
.pv-more{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,.8fr);gap:36px;align-items:center;margin-top:36px}
@media (max-width:800px){.pv-more{grid-template-columns:1fr;gap:20px}}
.pv-team{margin:34px auto 0;max-width:860px;display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:24px;align-items:center}
.pv-team a{display:block;line-height:0;box-shadow:0 8px 24px rgba(0,0,0,.35);border:4px solid #f4ece0}
.pv-team img{width:100%;height:auto;display:block}
.pv-team figcaption{font-size:16px;line-height:1.55;color:#f3e6dc;font-style:italic}
.pv-team figcaption em{font-style:normal;font-weight:600}
.pv-rev{grid-template-columns:minmax(0,1fr) minmax(0,1.35fr)}
.pv-rev a{order:2}
.pv-cap-head{display:block;font-style:normal;font-family:var(--serif,Georgia,serif);font-weight:700;font-size:22px;line-height:1.25;color:#fff;margin-bottom:8px}
@media (max-width:760px){.pv-team{grid-template-columns:1fr;gap:12px}.pv-rev a{order:0}}
.pv-grid{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:36px;align-items:center}
.pv-text .eyebrow{color:var(--amber,#e9b44c)}
.pv-text h2{color:#fff;font-size:clamp(26px,3.2vw,38px);line-height:1.15;margin:6px 0 12px}
.pv-text h2 em{color:var(--amber,#e9b44c);white-space:nowrap}
.pv-text p{font-size:17px;margin:0 0 18px;color:#f3e6dc}
.pv-btns{display:flex;flex-wrap:wrap;gap:12px}
.pv-text .pv-credit{font-size:14px;margin:16px 0 0;color:#ead3c8}
.pv-credit a{color:#fff}
.btn-line-light{border:2px solid #f4ece0;color:#f4ece0}
.btn-line-light:hover{background:#f4ece0;color:var(--dark)}
.pv-fund{display:grid;grid-template-columns:auto minmax(0,1fr);gap:36px;align-items:center;margin-top:36px;background:#fff7f9;color:var(--ink);border-top:5px solid #e0457b;border-radius:4px;padding:26px;box-shadow:0 8px 24px rgba(0,0,0,.25)}
.pf-poster{display:block;line-height:0;box-shadow:0 4px 14px rgba(0,0,0,.2);justify-self:start;align-self:center}
.pf-poster img{width:300px;height:auto}
.pf-text>:last-child{margin-bottom:0}
.pf-poster img{display:block}
.pf-text .eyebrow{color:#c2185b}
.pf-text h3{font-size:clamp(24px,2.6vw,34px);margin:6px 0 14px;line-height:1.2;color:#1c2a4a}
.pf-text p,.pf-text li{font-size:17px;color:#2b2b2b}
.pf-text p{margin:0 0 14px}
.pf-text ul{margin:0 0 16px;padding-left:22px}.pf-text li{margin-bottom:4px}
.pf-text li::marker{color:#e0457b}
.pf-tag{font-style:italic;font-weight:600;color:#c2185b!important;font-size:18px!important}
.pf-when{border-left:4px solid #e0457b;padding-left:10px}
@media (max-width:960px){.pv-fund{grid-template-columns:1fr;padding:22px}.pf-poster{justify-self:center}.pf-poster img{width:100%;max-width:360px;height:auto}}
.pv-frame{position:relative;aspect-ratio:16/9;background:#000;box-shadow:0 8px 24px rgba(0,0,0,.4)}
.pv-frame iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
@media (max-width:800px){.pv-grid{grid-template-columns:1fr;gap:20px}.pv-frame{order:-1}}
.santa-feature{padding:28px 0 8px}
.nb-gift{padding:28px 0 8px}
.sf-video{max-width:760px;margin:0 auto 26px}
.sf-video .eyebrow{text-align:center;margin-bottom:8px}
.sf-video .pv-frame{box-shadow:0 8px 24px rgba(0,0,0,.25)}
.nbg-card{display:grid;grid-template-columns:200px minmax(0,1fr);gap:36px;align-items:center;background:#1e5631;color:#f4ece0;border-radius:6px;padding:32px 40px;box-shadow:inset 0 0 0 3px #e8b44a,inset 0 0 0 7px #1e5631,inset 0 0 0 8px rgba(232,180,74,.5)}
.nbg-cover{display:block;line-height:0;transform:rotate(-4deg);box-shadow:0 10px 24px rgba(0,0,0,.4)}
.nbg-cover img{width:100%;height:auto;display:block}
.nbg-text .eyebrow{color:#e8b44a}
.nbg-text h2{color:#fff;font-size:clamp(26px,3.2vw,38px);line-height:1.15;margin:6px 0 12px}
.nbg-text p{font-size:17px;margin:0 0 12px;color:#e9efe6}
.nbg-why{color:#fff!important}
.nbg-sizes{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0 10px}
.nbg-sizes .btn{display:inline-flex;flex-direction:column;align-items:flex-start;line-height:1.2}
.nbg-sizes .btn span{font-size:12px;font-weight:400;opacity:.8;margin-top:2px}
.nbg-sizes .btn-solid{background:#e8b44a;border-color:#e8b44a;color:#14131a}
.nbg-sizes .btn-line{border:2px solid #f4ece0;color:#f4ece0;background:transparent}
.nbg-note{font-size:14px!important;color:#c9d6c5!important;margin:0!important}
@media (max-width:700px){.nbg-card{grid-template-columns:1fr;padding:24px 22px;gap:22px}.nbg-cover{max-width:170px;margin:0 auto}}
.sf-card{position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:32px;align-items:center;background:#fff;border:12px solid #1e5631;border-image:repeating-linear-gradient(45deg,#174a28 0 3px,#2f7a45 3px 6px,#1e5631 6px 9px,#3d8f52 9px 11px) 12;padding:40px;margin:16px 0}
.sf-lights{position:absolute;inset:-12px;pointer-events:none;z-index:2}
.sf-strip{position:absolute;display:flex;justify-content:space-around;align-items:center}
.sf-top,.sf-bottom{left:18px;right:18px;height:26px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='48' height='26'%3E%3Cpath d='M0 13 Q12 21 24 13 T48 13' fill='none' stroke='%230f2e19' stroke-width='3'/%3E%3C/svg%3E") repeat-x center}
.sf-top{top:-7px}.sf-bottom{bottom:-7px}
.sf-left,.sf-right{top:18px;bottom:18px;width:26px;flex-direction:column;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='26' height='48'%3E%3Cpath d='M13 0 Q21 12 13 24 T13 48' fill='none' stroke='%230f2e19' stroke-width='3'/%3E%3C/svg%3E") repeat-y center}
.sf-left{left:-7px}.sf-right{right:-7px}
.sf-strip i{--c:#ff3b3b;display:block;width:13px;height:19px;background:var(--c);border-radius:50% 50% 50% 50%/40% 40% 60% 60%;position:relative;box-shadow:0 0 6px 2px var(--c);animation:sf-twinkle 1.8s ease-in-out infinite alternate}
.sf-strip i::before{content:"";position:absolute;left:3px;top:-4px;width:7px;height:6px;background:#3a3a2a;border-radius:2px}
.sf-strip i:nth-child(5n+2){--c:#ffd23f;animation-delay:-.4s}
.sf-strip i:nth-child(5n+3){--c:#3bd16f;animation-delay:-1.1s;animation-duration:2.3s}
.sf-strip i:nth-child(5n+4){--c:#3fa9ff;animation-delay:-.7s;animation-duration:1.5s}
.sf-strip i:nth-child(5n){--c:#ff8c2b;animation-delay:-1.5s;animation-duration:2.1s}
.sf-top i{transform:translateY(7px) rotate(var(--r,0deg))}.sf-top i:nth-child(odd){--r:12deg}.sf-top i:nth-child(even){--r:-12deg;transform:translateY(5px) rotate(var(--r))}
.sf-bottom i{transform:translateY(-7px) rotate(calc(180deg + var(--r,0deg)))}.sf-bottom i:nth-child(odd){--r:12deg}.sf-bottom i:nth-child(even){--r:-12deg}
.sf-left i{transform:translateX(6px) rotate(calc(-90deg + var(--r,0deg)))}.sf-left i:nth-child(odd){--r:12deg}
.sf-right i{transform:translateX(-6px) rotate(calc(90deg + var(--r,0deg)))}.sf-right i:nth-child(odd){--r:-12deg}
@keyframes sf-twinkle{0%{opacity:1;box-shadow:0 0 8px 3px var(--c)}55%{opacity:1}100%{opacity:.35;box-shadow:0 0 1px 0 var(--c)}}
@media (prefers-reduced-motion:reduce){.sf-strip i{animation:none}}
.sf-text h2{font-size:clamp(26px,3.2vw,38px);margin:4px 0 14px;line-height:1.15}
.sf-text p{font-size:17px;margin:0 0 12px}
.sf-when{font-size:19px!important;border-left:4px solid var(--red);padding-left:12px}
.sf-photo{display:block;line-height:0;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.sf-photo img{width:100%;height:auto;display:block}
@media (max-width:800px){.sf-card{grid-template-columns:1fr;padding:30px 24px}.sf-top i:nth-child(n+13),.sf-bottom i:nth-child(n+13){display:none}.sf-photo{order:-1}}
.sc-card{display:grid;grid-template-columns:260px minmax(0,1fr);gap:28px;align-items:center;background:#fff;border:1px solid var(--rule);border-top:4px solid var(--red);padding:24px}
.sc-poster{display:block;line-height:0;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.sc-poster img{width:100%;height:auto;display:block}
.sc-text h2{font-size:clamp(26px,3.2vw,36px);margin:4px 0 12px;line-height:1.15}
.sc-text p{font-size:17px;margin:0 0 10px}
.sc-rsvp{font-weight:600}.sc-rsvp a{color:var(--red)}
@media (max-width:700px){.sc-card{grid-template-columns:1fr;padding:18px}.sc-poster{max-width:340px;margin:0 auto}}
.crew-notice{padding:40px 0 0}
.hw-head{font-size:22px;margin:28px 0 8px}
.hw-figs{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;margin:16px 0 30px}
.hw-figs figure{margin:0;flex:0 1 auto}
.hw-figs img{height:205px;width:auto;max-width:100%;display:block;box-shadow:0 8px 20px rgba(60,40,20,.22)}
.hw-figs figcaption{font-size:14px;color:var(--ink-2);margin-top:8px;font-style:italic;font-family:var(--serif)}
@media (max-width:620px){.hw-figs img{height:auto;width:100%}.hw-figs figure{flex:1 1 100%}}
.crew-notice + section{padding-top:40px}
.crew-notice + .crew-notice{padding-top:16px}
.past-nudge,.crew-notice + .past-nudge{padding:16px 0 0}
.past-nudge p{margin:0;padding:12px 16px;border-left:5px solid var(--dark);background:#fff;border:1px solid var(--rule);border-left:5px solid var(--dark);font-size:16px}
.past-nudge a{font-weight:700}
.past-nudge + .crew-notice{padding-top:16px}
.crew-notice.aud a{border-left-color:var(--amber)}
.crew-notice.aud .cn-tag{color:#9a6a00}
.crew-notice a{display:flex;align-items:center;gap:22px;padding:16px;background:#fff;border:1px solid var(--rule);border-left:5px solid var(--red);color:var(--ink);text-decoration:none;box-shadow:0 4px 16px rgba(0,0,0,.06)}
.crew-notice a:hover{border-color:var(--red);box-shadow:0 6px 20px rgba(0,0,0,.1)}
.crew-notice .cn-img{flex:0 0 auto;width:240px;height:auto;display:block;border:1px solid var(--rule)}
.crew-notice .cn-body{display:flex;flex-direction:column;gap:4px;min-width:0}
.crew-notice .cn-tag{font-family:var(--display);font-weight:700;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--red)}
.crew-notice .cn-head{font-family:var(--serif);font-weight:700;font-size:clamp(22px,2.4vw,28px);line-height:1.15}
.crew-notice .cn-text{font-size:16px;line-height:1.45;color:var(--ink-2)}
.crew-notice .cn-more{margin-top:4px;font-weight:700;color:var(--red)}
@media (max-width:620px){.crew-notice a{flex-direction:column;align-items:stretch;gap:14px}.crew-notice .cn-img{width:100%}}
.crew-call{display:grid;grid-template-columns:200px minmax(0,1fr);gap:24px;align-items:start;margin:8px 0 28px;padding:22px;background:#fff;border:1px solid var(--rule);border-top:4px solid var(--red)}
.crew-call .crew-poster{display:block;line-height:0;box-shadow:0 4px 14px rgba(0,0,0,.15)}
.crew-call .crew-poster img{width:100%;height:auto;display:block}
.crew-call h3{font-size:24px;margin:4px 0 8px}
.crew-call p,.crew-call li{font-size:16px}
.crew-call.aud{border-top-color:var(--amber)}
.crew-call dl{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:10px 0 12px;font-size:16px}.crew-call dt{font-weight:700}.crew-call dd{margin:0}
.crew-call ul{margin:8px 0 12px;padding-left:20px}
.crew-link{border-left:3px solid var(--red);padding:8px 12px;background:#fff}
@media (max-width:620px){.crew-call{grid-template-columns:1fr}.crew-call .crew-poster{max-width:220px}}
footer .legal .credit{margin-top:10px;font-size:12px;opacity:.85}
footer .legal .credit a{display:inline;padding:0;color:inherit;text-decoration:underline;text-underline-offset:2px}
footer .legal .credit a:hover{color:var(--amber)}
.ns-float{position:fixed;top:0;left:0;right:0;z-index:60;display:flex;align-items:center;background:#0E0D13;border-top:1px solid #2E2D38;opacity:0;visibility:hidden;transform:translateY(-8px);transition:opacity .45s ease,transform .45s ease,visibility 0s linear .45s}
.ns-float.show{opacity:1;visibility:visible;transform:none;transition:opacity .45s ease,transform .45s ease,visibility 0s}
.ns-float form{display:flex;align-items:center;justify-content:center;gap:10px;width:100%}
.ns-float label{font-family:var(--serif);font-weight:700;font-size:17px;color:#F3EEE4;white-space:nowrap;margin-right:4px}
.ns-float .nf-short{display:none}
.ns-float input{font:inherit;font-size:14px;width:220px;min-width:0;height:32px;padding:0 10px;border:1px solid #3A3846;border-radius:2px;background:#1E1D26;color:#F3EEE4}
.ns-float input::placeholder{color:#8E8778}
.ns-float input:focus{outline:2px solid var(--amber);outline-offset:1px;border-color:var(--amber)}
.ns-float button{font:700 13px var(--sans);height:32px;padding:0 14px;border:0;border-radius:2px;background:var(--amber);color:var(--dark);cursor:pointer;white-space:nowrap}
@media (max-width:620px),(max-height:500px) and (orientation:landscape){
  .ns-float .nf-long{display:none}.ns-float .nf-short{display:inline}
  .ns-float label{font:700 12px var(--sans);letter-spacing:.04em}
  .ns-float form{gap:8px}
  .ns-float input{flex:1 1 auto;width:auto;max-width:260px;height:28px;font-size:13px}
  .ns-float button{height:28px;font-size:12px;padding:0 12px}
}
@media (prefers-reduced-motion:reduce){.ns-float,.ns-float.show{transition:none;transform:none}}


.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.news-strip{background:var(--dark);color:#F3EEE4;padding:30px 0}
.news-strip .wrap{display:flex;align-items:center;justify-content:space-between;gap:20px 40px;flex-wrap:wrap}
.news-strip h2{font-size:clamp(24px,2.6vw,32px);color:#F3EEE4}
.news-strip p{margin:4px 0 0;color:#BFB4A3;font-size:16px}
.news-strip form{display:flex;gap:10px;flex:0 1 460px;flex-wrap:wrap}
.news-strip input{font:inherit;flex:1 1 220px;min-width:0;width:100%;min-height:48px;padding:0 14px;border:1px solid #3A3846;border-radius:2px;background:#1E1D26;color:#F3EEE4}
.news-strip input::placeholder{color:#8E8778}
.news-strip input:focus{outline:2px solid var(--amber);outline-offset:1px;border-color:var(--amber)}
.news-strip button{font:700 16px var(--sans);min-height:48px;padding:0 24px;border:0;border-radius:2px;background:var(--amber);color:var(--dark);cursor:pointer}
@media (max-width:520px){.news-strip form{flex-basis:100%;min-width:0}.news-strip input{flex-basis:100%}.news-strip button{flex:1 1 100%}}

footer a.soc-link{display:flex;align-items:center;gap:8px}
.soc{width:16px;height:16px;flex:0 0 16px;opacity:.85}
footer a.soc-link:hover .soc{opacity:1}
/* centre the hero "Next on stage" ticket when it drops below the text */
@media (max-width:960px){.hero-c .ticket{margin-left:auto;margin-right:auto}}
.ticket img.full{aspect-ratio:auto;height:auto}  /* a hero image already cut to size: show it whole */
/* phones held sideways: keep the pinned bar slim */
@media (max-height:500px) and (orientation:landscape){
  nav.sticky-nav ul{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;padding:0 8px;scrollbar-width:none}
  nav.sticky-nav li:first-child{margin-left:auto}
  nav.sticky-nav li:last-child{margin-right:auto}
  nav.sticky-nav li:last-child{margin-right:0;position:sticky;right:0;z-index:1;padding-left:26px;background:linear-gradient(90deg,rgba(20,19,26,0),var(--dark) 22px)}
  nav.sticky-nav ul::-webkit-scrollbar{display:none}
  nav.sticky-nav a{padding:10px 8px;font-size:11px;letter-spacing:.08em;white-space:nowrap}
  nav.sticky-nav a.tix{padding:5px 12px;margin:5px 4px}
  .nav-strip .mini-news{display:none!important}
  .nav-strip .wrap{justify-content:center;padding-top:4px;padding-bottom:4px}
  .mini-news-link{display:inline-block!important;font:700 12px var(--sans);letter-spacing:.04em;color:var(--amber);border:1px solid var(--amber);padding:3px 12px;border-radius:2px;text-decoration:none}
  [id]{scroll-margin-top:84px}
}
a.thumb{display:block;transition:transform .15s,box-shadow .15s}
a.thumb:hover{transform:translateY(-2px);box-shadow:0 8px 18px rgba(0,0,0,.25)}
.map-band{position:relative;height:240px;background:#2A2D3A;border-bottom:1px solid var(--rule)}
.map-band iframe{display:block;width:100%;height:100%;border:0;filter:grayscale(.25) contrast(1.05)}
.map-link{position:absolute;inset:0;display:flex;align-items:flex-end;justify-content:center;padding:16px;text-decoration:none}
.map-link span{background:var(--dark);color:#F3EEE4;font-weight:700;font-size:15px;padding:10px 18px;border-radius:3px;box-shadow:0 6px 16px rgba(0,0,0,.3)}
.map-link:hover span,.map-link:focus-visible span{background:var(--amber);color:var(--dark)}
@media (max-width:620px){.map-band{height:190px}.map-link span{font-size:13px;padding:8px 12px;text-align:center}}
.sponsor-band{margin-top:36px;padding-top:24px;border-top:1px solid #2E2D38;text-align:center;--g:clamp(8px,3vw,40px);--t:min(108px,calc((100vw - 48px - 4 * var(--g)) / 8.3))}
.sb-head{font-family:var(--display);font-weight:700;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#BFB4A3;margin-bottom:16px}
.nb-row{display:flex;gap:32px;align-items:flex-start}
.nb-row>div{flex:1 1 auto}
.nb-row img{flex:0 0 auto;width:200px;max-width:40%;height:auto;box-shadow:0 14px 28px rgba(60,40,20,.25);margin-top:6px}
.nb-withhead h2{margin-top:0}
.nb-withhead{margin-top:48px}
.nb-withhead img{margin-top:var(--nb-cap,10px)}
@media (max-width:560px){.nb-row{flex-direction:column}.nb-row img{width:180px;max-width:60%;order:2}}
.st-mail,.st-reg a{overflow-wrap:anywhere}
.st-dir{float:right;width:220px;margin:6px 0 16px 28px}
.st-dir img{width:100%;height:auto;display:block;box-shadow:0 12px 26px rgba(60,40,20,.25)}
.st-dir figcaption{font-family:var(--serif);font-style:italic;font-size:14px;color:var(--ink-2);margin-top:8px}
@media (max-width:560px){.st-dir{float:none;width:200px;margin:0 0 18px}}
.st-intro{max-width:760px;margin:0 0 28px;font-size:18px}
.st-class h3{font-size:30px;margin:4px 0 10px}
.st-class .st-when{margin:12px 0}
.st-fees{list-style:none;padding:14px 0 0;margin:14px 0 0;border-top:1px solid var(--rule);display:flex;flex-direction:column;gap:8px;font-size:16px}
.st-fees b{font-family:var(--marquee);font-size:22px;color:var(--ink)}
.st-fees span{display:block;font-size:14px;color:var(--ink-2)}
.st-reg{margin-top:28px;max-width:none}
.st-shows{list-style:none;padding:0!important;margin:20px 0 8px!important;display:flex;flex-direction:column;gap:18px}
.st-show{display:flex;gap:20px;align-items:flex-start;padding:0 0 18px;border-bottom:1px solid var(--rule)}
.st-show .d{flex:0 0 64px;text-align:center;font-family:var(--marquee);font-weight:900;font-size:34px;line-height:1;color:var(--ink)}
.st-show .d small{display:block;font-family:var(--display);font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:var(--red);margin-bottom:4px;font-weight:700}
.st-show h3{margin:0 0 4px;font-size:24px}
.st-show p{margin:0 0 4px}
.st-show .st-tix{font-size:15px;color:var(--ink-2)}
.ev-year{display:flex;align-items:center;gap:18px;padding:26px 0 10px;border-bottom:2px solid var(--ink);font-family:var(--display);font-weight:700;font-size:20px;letter-spacing:.22em;color:var(--red)}
.ev-year span{white-space:nowrap}
.past-events{list-style:none;margin:0;padding:0;border-top:2px solid var(--ink)}
.past-ev{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1.4fr) minmax(0,1fr);gap:6px 24px;align-items:baseline;padding:14px 0;border-bottom:1px solid var(--rule);font-size:16px}
.past-ev .pe-date{color:var(--ink-2);font-size:15px}
.past-ev a{font-family:var(--serif);font-weight:700;font-size:19px;color:var(--ink);text-decoration:none}
.past-ev a:hover{color:var(--red)}
.past-ev .pe-by{color:var(--ink-2);font-size:15px}
@media (max-width:700px){.past-ev{grid-template-columns:1fr;gap:2px}}
.ended{margin-top:26px;padding:16px 20px;border-left:4px solid var(--amber);background:rgba(255,255,255,.06);color:#F3EEE4;font-size:17px;max-width:620px}
.ended a{color:var(--amber);font-weight:700}
.ticket .t .also{display:block;margin-top:4px;font-weight:600;color:var(--red)}
.perf-h{margin:28px 0 10px;font-size:22px}
.perfs{list-style:none;padding:0!important;margin:0 0 20px!important;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px 18px;font-size:16px}
.perfs li{padding:8px 12px;background:#fff;border:1px solid var(--rule);margin:0!important}
.perfs li span{display:inline-block;width:34px;font-weight:700;color:var(--red)}
.perfs li.mat{border-color:var(--amber);background:#FFF8E6}
.perfs li b{color:var(--red)}
.facts-row .t-mat{color:var(--amber)}
.facts-row .t-note{display:block;margin-top:12px;padding-top:12px;border-top:1px solid rgba(243,238,228,.25);color:var(--amber)}
.ppds-logo{display:block;width:100%;max-width:240px;height:auto}
.nudge-pair .wrap{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.nudge-pair p{padding:18px 20px!important;display:flex;flex-direction:column;justify-content:center;gap:4px}
.nudge-pair p.np-withlogo{flex-direction:row;align-items:center;justify-content:flex-start;gap:18px}
.np-withlogo img{width:50px;height:auto;flex:0 0 auto;display:block}
.np-withlogo img[src*="stages-badge"]{width:73px}
.np-withlogo img[src*="ppds-logo"]{width:58px}
.st-head{align-items:center}
.st-logo{width:130px;height:auto;flex:0 0 auto}
@media (max-width:560px){.st-logo{width:90px}}
.np-withlogo .np-body{display:flex;flex-direction:column;gap:4px}
.nudge-pair .np-k{font-family:var(--display);font-weight:700;font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:var(--red)}
@media (max-width:760px){.nudge-pair .wrap{grid-template-columns:1fr}}
.ar{margin:10px 0 4px;flex:1 1 100%;min-width:0}
.ps-season li.ps-withposter:has(> .ar){flex-wrap:wrap}
.ps-season li.ps-withposter:has(> .ar) > .ps-text{flex:1 1 0;min-width:0}
.ps-withposter > .ar{margin-left:0}
.ar summary{display:flex;flex-wrap:nowrap;align-items:center;gap:4px 8px;max-width:100%;cursor:pointer;list-style:none;font-family:var(--sans);font-size:13px;font-weight:600;line-height:1.35;color:var(--red);user-select:none}
.ar-tag{white-space:nowrap}
.ar-lbl{display:inline-flex;align-items:center;gap:6px;min-width:0;white-space:nowrap}
.ar summary::-webkit-details-marker{display:none}
.ar-lbl::after{content:'';flex:0 0 auto;width:6px;height:6px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .2s}
.ar[open] .ar-lbl::after{transform:translateY(1px) rotate(-135deg)}
.ar summary:hover .ar-lbl,.ar summary:focus-visible .ar-lbl{text-decoration:underline}
.ar-tag{font-family:var(--display);font-size:10px;letter-spacing:.14em;text-transform:uppercase;background:var(--red);color:#fff;border-radius:999px;padding:3px 9px}
.ar-body{margin-top:10px;background:#fff;border:1px solid var(--rule);border-left:3px solid var(--amber);border-radius:4px;padding:14px 16px 16px;font-size:14px;line-height:1.45}
.ar-lead{margin:0 0 12px;font-style:italic;color:var(--ink-2)}
.ar-awards{margin:0 0 14px}
.ar-awards h4{margin:0;font-family:var(--display);font-size:15px;line-height:1.3;display:flex;align-items:baseline;gap:6px}
.ar-sub{margin:2px 0 6px;font-size:12px;color:var(--ink-2)}
.ar-aw{font-size:13.5px;margin:0 0 3px;padding-left:14px;position:relative}
.ar-aw::before{content:'';position:absolute;left:2px;top:.6em;width:5px;height:5px;border-radius:50%;background:var(--amber)}
.ar-aw b{font-weight:600}
.ar-aw span::before{content:' · '}
.ar-quote{margin:4px 0 14px;padding:6px 12px;border-left:3px solid var(--red);font-style:italic;color:var(--ink)}
.ar-quote cite{display:block;margin-top:4px;font-style:normal;font-size:12px;color:var(--ink-2)}
.ar-quote cite::before{content:'— '}
.ar-clip video{display:block;width:100%;height:auto;aspect-ratio:4/3;background:#000;border-radius:3px}
.ar-hero{margin:0 0 14px}.ar-hero a{display:block;line-height:0}.ar-hero img{display:block;width:100%;height:auto;border-radius:3px}.ar-hero figcaption{font-size:12px;line-height:1.4;color:var(--ink-2);margin-top:5px}
.ar-photos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0 0 12px}
.ar-photos figure{margin:0}
.ar-photos.ar-one{grid-template-columns:1fr}.ar-photos.ar-two{grid-template-columns:repeat(2,minmax(0,1fr))}.ar-photos.ar-one img{aspect-ratio:auto}.ar-photos.ar-one figcaption,.ar-photos.ar-two figcaption{font-size:13px}
.ar-photos.ar-still{grid-template-columns:repeat(2,minmax(0,1fr))}.ar-photos.ar-still figure:first-child:nth-last-child(2n+1){grid-column:1/-1}.ar-photos.ar-still img{aspect-ratio:auto}
.ps-voty{margin-top:32px}.ps-voty .voty-logo{display:block;width:110px;height:auto;margin:0 auto 14px}.ps-voty h3{margin:0 0 6px;text-align:center}.ps-voty .ps-note{margin:0 0 16px}.ps-musicals.ps-voty ul{grid-auto-flow:column;grid-template-rows:repeat(var(--r3),auto)}@media (max-width:900px){.ps-musicals.ps-voty ul{grid-template-rows:repeat(var(--r2),auto)}}@media (max-width:520px){.ps-musicals.ps-voty ul{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 16px}}
.ar-cards{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin:0 0 12px}.ar-cards a{grid-column:span 2;max-width:500px}.ar-cards a.wide{grid-column:span 3}.ar-cards > img{grid-column:span 2;max-width:500px}.ar-cards img{display:block;width:100%;height:auto;border-radius:3px;border:1px solid var(--rule)}
.ar-photos a{display:block;line-height:0}
.ar-photos img{display:block;width:100%;aspect-ratio:3/2;height:auto;object-fit:cover;border-radius:3px}
.ar-photos figcaption{font-size:11.5px;line-height:1.35;color:var(--ink-2);margin-top:4px}
.ar-sec{margin:0 0 12px}
.ar-svg{width:1.4em;height:1.4em;display:block;align-self:center}
.ar-sec h4{margin:0 0 6px;font-family:var(--display);font-size:15px;line-height:1.3;display:flex;align-items:baseline;gap:6px}
.ar-credits{margin:0}
.ar-cr{display:grid;grid-template-columns:minmax(90px,36%) 1fr;gap:0 10px;padding:3px 0;border-top:1px dotted var(--rule);font-size:13.5px}
.ar-cr:first-child{border-top:0}
.ar-cr dt{font-weight:600;color:var(--ink)}
.ar-cr1{grid-template-columns:1fr}
.ar-cr dd{margin:0;color:var(--ink-2)}
.ar-notes p{margin:0 0 6px;font-size:13.5px}
.ar-q-sm{font-size:13.5px;margin:0 0 8px;padding:4px 12px}
.ar-photos img{object-position:50% 25%}
@media (max-width:420px){.ar-cr{grid-template-columns:1fr}}
.pf-video{margin:10px 0 0;font-size:13.5px}
.pf-video{color:var(--amber)}
.pf-video a{color:var(--amber)}
.pf-video a:hover{color:#F6D58E}
.pf-vsrc{color:#BFB4A3;font-size:12px}
.ar-vids{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;margin:0 0 12px}
.ar-vid{margin:0}
.ar-yt{position:relative;display:block;width:100%;aspect-ratio:16/9;padding:0;border:0;border-radius:4px;overflow:hidden;background:#000;cursor:pointer}
.ar-yt img{width:100%;height:100%;object-fit:cover;display:block;opacity:.92;transition:opacity .15s}
.ar-yt:hover img,.ar-yt:focus-visible img{opacity:1}
.ar-play{position:absolute;left:50%;top:50%;width:56px;height:40px;margin:-20px 0 0 -28px;border-radius:10px;background:rgba(160,24,32,.92);transition:background .15s}
.ar-play::after{content:'';position:absolute;left:23px;top:12px;border-style:solid;border-width:8px 0 8px 14px;border-color:transparent transparent transparent #fff}
.ar-yt:hover .ar-play,.ar-yt:focus-visible .ar-play{background:var(--red)}
.ar-vid iframe{display:block;width:100%;aspect-ratio:16/9;border:0;border-radius:4px;background:#000}
.ar-vid figcaption{font-size:12.5px;line-height:1.35;margin-top:5px;color:var(--ink)}
.ar-vid .ar-src{display:inline;color:var(--ink-2);font-size:11.5px}
.ar-links p{display:flex;gap:6px;margin:3px 0;font-size:13px;flex-wrap:wrap}
.ar-links p > span:first-child{flex:0 0 auto}
.ar-links p a{flex:1 1 0;min-width:0}
@media (max-width:420px){.ar-photos{grid-template-columns:repeat(2,minmax(0,1fr))}}
.ps-top{text-align:center;margin:12px 0 56px}
.ps-top a{font-family:var(--display);font-weight:700;font-size:13px;letter-spacing:.18em;text-transform:uppercase;color:var(--red);text-decoration:none;border-bottom:1px solid currentColor;padding-bottom:2px}
.ps-top a:hover{color:var(--red-dk)}
.ps-sp{text-align:center;width:66%;margin:0 auto 24px;background:#fff;border:1px solid var(--rule);padding:16px 14px 18px;box-sizing:border-box;border-radius:6px}
.ps-sp-h{font-family:var(--display);font-size:11px;line-height:1.5;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-2);margin-bottom:10px}
.ps-sp-logo{display:inline-block;line-height:0;opacity:.92;transition:opacity .15s}
a.ps-sp-logo:hover,a.ps-sp-logo:focus-visible{opacity:1}
.ps-sp-logo img{height:64px;width:auto;max-width:220px;object-fit:contain;display:block}
.ps-sp-logo img{max-width:100%}
.sp-band-page{text-align:center;margin:-28px 0 72px;--g:clamp(8px,3vw,40px);--t:min(96px,calc((100vw - 48px - 4 * var(--g)) / 8.3))}
.sp-band-page .sb-head{font-family:var(--display);font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:var(--ink-2);margin-bottom:16px}
.sp-band-page .sb-row .sp-logo:not(.flush){border:1px solid var(--rule)}
.sp-home .sp-band-page{margin:0;padding:0}
.sp-home{position:sticky;top:0;z-index:40;background:var(--paper);margin:-34px 0 46px;padding:10px 0 18px;transition:box-shadow .25s ease}
.sp-home .sb-head{transition:opacity .2s ease}
.sp-home.is-stuck{box-shadow:0 8px 18px rgba(20,19,26,.16)}
.sp-home.sp-top{margin:0;padding:18px 0 16px;border-bottom:1px solid var(--rule)}
.sp-home.sp-top{padding:calc(18px - 12px * var(--p,0)) 0 calc(16px - 10px * var(--p,0))}
.sp-top .sp-band-page{--t:calc(min(96px,calc((100vw - 48px - 4 * var(--g)) / 8.3)) * (1 - .5 * var(--p,0)))}
.sp-top .sb-head{font-size:calc(13px - 4px * var(--p,0));margin-bottom:calc(16px - 11px * var(--p,0))}
.sb-row{display:flex;flex-wrap:nowrap;justify-content:center;align-items:center;gap:var(--g)}
.sb-row .sp-logo{flex:0 0 auto;width:auto;height:var(--t);padding:calc(var(--t) * .1);background:#FFFFFF;border-radius:3px;opacity:1;box-sizing:border-box}
.sb-row .sp-logo img{display:block;height:100%;width:auto;max-width:none;max-height:none}
.sb-row .sp-logo.flush{padding:0;background:none;border-radius:0}
.sb-row.sb-bal{display:grid;grid-template-columns:minmax(max-content,1fr) auto minmax(max-content,1fr);width:fit-content;max-width:100%;margin:0 auto;gap:0}
.sb-bal .sb-half{display:flex;align-items:center;justify-content:space-between;gap:calc(var(--g) * .75)}
.sb-bal .sb-half>span{width:0}
img[src^="img/sponsor-pwa.png"],img[src*="/sponsor-pwa.png"]{transform:scale(1.1)}
.sp-row.light .sp-logo.flush{padding:0;border:0;background:none}
.sb-more{display:inline-block;margin-top:14px;font-size:13px;color:var(--amber)!important;padding:0}
.foot-extra{display:flex;flex-wrap:wrap;gap:28px 48px;align-items:flex-end;justify-content:space-between;margin-top:40px}
.foot-extra .member-badge{margin-top:0}
.sp-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:10px}
.sp-logo{display:flex;align-items:center;justify-content:center;width:112px;height:60px;background:#FFFFFF;border-radius:3px;padding:6px;opacity:.88;transition:opacity .15s}
.sp-logo:hover{opacity:1}
.sp-logo img{max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain}
.sp-row.light{justify-content:center}
.sp-row.light .sp-logo{background:#fff;border:0;opacity:1}
.member-badge{display:inline-flex;align-items:center;gap:16px;margin-top:36px;text-decoration:none;color:#C9C3B8}
.member-badge img{width:72px;height:72px;flex:0 0 72px}
.member-badge b{display:block;font-family:var(--display);font-size:14px;letter-spacing:.12em;text-transform:uppercase;color:#F3EEE4}
.member-badge small{display:block;font-size:13px;margin-top:4px}
.member-badge:hover b{color:var(--amber)}
.foot-map{margin:12px 0 8px;border:1px solid #3A3846;border-radius:3px;overflow:hidden;max-width:300px}
.foot-map iframe{display:block;width:100%;height:150px;border:0;filter:grayscale(.35) contrast(1.05)}
.roles{columns:3;column-gap:28px}
@media (max-width:620px){.roles{columns:2}}
/* sticky main menu */
.top .masthead{padding-bottom:14px}
.sticky-bar{position:sticky;top:0;z-index:50;box-shadow:0 6px 18px rgba(0,0,0,.28)}
.nav-strip{background:#0E0D13;border-top:1px solid #2E2D38}
.nav-strip .wrap{display:flex;justify-content:center;align-items:center;padding-top:6px;padding-bottom:6px}
.mini-news-link{display:none}
@media (max-width:620px){.nav-strip .mini-news{display:none}.nav-strip .wrap{justify-content:center;padding-top:5px;padding-bottom:5px}.mini-news-link{display:inline-block;font:700 12px var(--sans);letter-spacing:.04em;color:var(--amber);border:1px solid var(--amber);padding:4px 12px;border-radius:2px;text-decoration:none}}
nav.main.sticky-nav{margin:0;background:var(--dark);border-top:1px solid #3A3846;border-bottom:1px solid #3A3846}
nav.sticky-nav a{color:#F3EEE4}
nav.sticky-nav a:hover{color:var(--amber)}
nav.sticky-nav a[aria-current="page"]{color:var(--amber)}
nav.sticky-nav a.tix{background:var(--amber);color:var(--dark);margin:6px 0 6px 8px;padding:8px 18px;border-radius:2px}
nav.sticky-nav a.tix:hover{background:#F6D58E;color:var(--dark)}
[id]{scroll-margin-top:calc(var(--stick,96px) + 16px)}
section.block[id]{scroll-margin-top:calc(var(--stick,96px) - 44px)}
body{overflow-x:clip}
@media (max-width:760px){
  nav.sticky-nav ul{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;padding:0 8px;scrollbar-width:none}
  nav.sticky-nav ul::-webkit-scrollbar{display:none}
  nav.sticky-nav a{padding:12px 10px;font-size:12px;white-space:nowrap}
  nav.sticky-nav a.tix{padding:6px 12px;margin:6px 4px}
  nav.sticky-nav li:last-child{position:sticky;right:0;z-index:1;padding-left:26px;background:linear-gradient(90deg,rgba(20,19,26,0),var(--dark) 22px)}
}
/* home icon at the left of the main nav */
nav.main{position:relative}
nav.main a.home-ico{display:flex;align-items:center;justify-content:center;height:100%;padding:12px 12px}
nav.main a.home-ico svg{display:block}
@media (min-width:1100px){nav.main li.home-li{position:absolute;left:max(12px,calc(50% - 590px + 12px));top:0;bottom:0;display:flex;align-items:center}}
@media (min-width:761px) and (max-width:1099px){nav.sticky-nav ul{gap:0 2px}nav.sticky-nav a{padding:14px 11px;letter-spacing:.12em}nav.sticky-nav a.home-ico{padding:10px 6px}}
@media (max-width:760px){nav.sticky-nav li.home-li{position:sticky;left:0;z-index:1;padding-right:18px;background:linear-gradient(270deg,rgba(20,19,26,0),var(--dark) 16px)}nav.sticky-nav a.home-ico{padding:10px 8px}}
@media (max-height:500px) and (orientation:landscape){nav.sticky-nav li.home-li{position:sticky;left:0;z-index:1;padding-right:18px;background:linear-gradient(270deg,rgba(20,19,26,0),var(--dark) 16px)}}
.util-right{display:flex;flex-direction:column;align-items:flex-end;gap:8px}
.mini-news{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px}
.mini-news label{color:#BFB4A3}
.mini-news input{font:inherit;font-size:13px;width:170px;min-height:32px;padding:4px 10px;border:1px solid #3A3846;border-radius:2px;background:#1E1D26;color:#F3EEE4}
.mini-news input::placeholder{color:#8E8778}
.mini-news input:focus{outline:2px solid var(--amber);outline-offset:1px;border-color:var(--amber)}
.mini-news button{font:700 13px var(--sans);min-height:32px;padding:4px 12px;border:1px solid var(--amber);border-radius:2px;background:transparent;color:var(--amber);cursor:pointer}
.mini-news button:hover{background:var(--amber);color:var(--dark)}

/* ===== full site additions ===== */
.skip{position:absolute;left:-9999px;top:0;background:var(--amber);color:var(--dark);padding:10px 16px;z-index:10;font-weight:700}
.skip:focus{left:16px;top:16px}
nav.main a[aria-current="page"]{color:var(--amber)}
.page-head{position:relative;overflow:hidden;background:var(--dark);color:#F3EEE4;padding:56px 0 64px;border-top:1px solid #2E2D38}
.page-head .bg{position:absolute;top:0;right:0;width:55%;height:100%;object-fit:cover;opacity:.18;filter:sepia(.5)}
.page-head .shade{position:absolute;inset:0;background:linear-gradient(90deg,var(--dark) 40%,rgba(20,19,26,.6) 100%)}
.page-head .wrap{position:relative}
.crumbs{font-size:14px;color:#BFB4A3;margin-bottom:14px}
.crumbs a{color:#BFB4A3}
.page-head .eyebrow{color:var(--amber)}
.page-head h1{font-family:var(--serif);font-size:clamp(38px,5.4vw,64px);margin-top:10px;line-height:1.05}
.page-head p.sub{font-size:20px;color:#DDD7CC;max-width:680px;margin:18px 0 0}
.layout{display:flex;flex-wrap:wrap;gap:48px;align-items:flex-start}
.layout .main{flex:999 1 560px;min-width:0}
.layout aside{flex:1 1 300px;min-width:0;max-width:420px}
.prose{max-width:760px}
.prose h2{font-size:clamp(28px,3.2vw,38px);margin:48px 0 14px}
.prose h2:first-child{margin-top:0}
.prose h3{font-size:22px;margin:28px 0 8px}
.prose p{margin:0 0 16px;color:var(--ink-2)}
.prose ul{margin:0 0 16px;padding-left:22px;color:var(--ink-2)}
.prose li{margin-bottom:6px}
.prose strong{color:var(--ink)}
.note{background:var(--paper-2);border-left:4px solid var(--gold);padding:16px 20px;margin:20px 0;font-size:16px;color:var(--ink-2)}
.box{background:#fff;border:1px solid var(--rule);padding:28px;display:flex;flex-direction:column;gap:12px}
.box h3{font-size:22px}
.box p{margin:0;color:var(--ink-2);font-size:16px}
.box dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 14px;font-size:16px}
.box dt{font-weight:700}
.box dd{margin:0;color:var(--ink-2)}
.box.dark{background:var(--dark);color:#F3EEE4;border-color:var(--dark)}
.box.dark p,.box.dark dd{color:#C9C3B8}
.box.dark a{color:var(--amber)}
.stack{display:flex;flex-direction:column;gap:20px}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
.cards.two{grid-template-columns:repeat(2,minmax(0,1fr))}
.cards.four{grid-template-columns:repeat(4,minmax(0,1fr))}
@media (max-width:980px){.cards,.cards.four{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:620px){.cards,.cards.two,.cards.four{grid-template-columns:1fr}}
.people{width:100%;border-collapse:collapse;font-size:17px}
.people th,.people td{text-align:left;padding:12px 10px;border-bottom:1px solid var(--rule);vertical-align:top}
.people th{font-family:var(--display);font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--red);font-weight:700}
.table-box{overflow-x:auto}
.docs{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule)}
.docs li{display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between;align-items:center;padding:16px 0;border-bottom:1px solid var(--rule)}
.docs b{font-family:var(--serif);font-size:19px;display:block}
.docs span{font-size:15px;color:var(--ink-2)}
.form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 20px}
.form label{display:flex;flex-direction:column;gap:6px;font-weight:700;font-size:15px}
.form .full{grid-column:1/-1}
.form input,.form select,.form textarea{font:inherit;font-weight:400;min-height:48px;padding:10px 14px;border:1.5px solid var(--ink);border-radius:2px;background:#fff;color:var(--ink)}
.form textarea{min-height:130px}
@media (max-width:620px){.form{grid-template-columns:1fr}}
.show-hero{background:var(--dark);color:#F3EEE4;padding:48px 0 64px;border-top:1px solid #2E2D38}
.show-hero .wrap{display:flex;flex-wrap:wrap;gap:48px;align-items:flex-start}
.show-hero .poster{flex:1 1 340px;min-width:0;max-width:460px}
.show-hero .poster img{box-shadow:0 22px 44px rgba(0,0,0,.5);border-radius:3px}
.show-hero .poster .crop-box{aspect-ratio:458/490;overflow:hidden;border-radius:3px;box-shadow:0 22px 44px rgba(0,0,0,.5)}
.show-hero .poster .crop-box img{width:300%;max-width:none;margin-top:-61%;box-shadow:none}
.show-hero .poster .crop-box.c2 img{margin-left:-100%}
.show-hero .poster .crop-box.c3 img{margin-left:-200%}
.show-hero .details{flex:999 1 440px;min-width:0}
.show-hero h1{font-family:var(--serif);font-size:clamp(40px,5.4vw,68px);line-height:1.02;margin:16px 0 0}
.show-hero .by{font-size:19px;color:#DDD7CC;margin-top:10px}
.show-hero .tag-live{border-color:#F3EEE4;color:#F3EEE4}
.facts-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:30px 0 0;border:1px solid #3A3846;border-radius:4px}
.facts-row div{padding:16px 18px;border-right:1px solid #3A3846}
.facts-row div:last-child{border-right:0}
.facts-row dt{font-family:var(--display);font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#BFB4A3;font-weight:700}
.facts-row dd{margin:6px 0 0;font-family:var(--serif);font-size:20px;line-height:1.25}
@media (max-width:620px){.facts-row{grid-template-columns:1fr}.facts-row div{border-right:0;border-bottom:1px solid #3A3846}.facts-row div:last-child{border-bottom:0}}
.show-hero .ctas{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin-top:26px}
.show-hero .ctas small{color:#BFB4A3;font-size:14px}
.ph{background:#FFF4D6;padding:0 4px;border-radius:2px}
"""

# ------------------------------------------------------------------ chrome
def header(active):
    hcur = ' aria-current="page"' if active == 'index.html' else ''
    links = [f'<li class="home-li"><a class="home-ico" href="index.html" aria-label="Home" title="Home"{hcur}><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M3 11.2 12 3.5l9 7.7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M5.5 9.6V20h4.6v-5.6h3.8V20h4.6V9.6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/></svg></a></li>']
    for href, label in NAV:
        cur = ' aria-current="page"' if href == active else ''
        links.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    links.append('<li><a class="tix" href="tickets.html">Buy Tickets</a></li>')
    return f'''<a class="skip" href="#content">Skip to content</a>
<div class="top">
<div class="utility">
  <div class="wrap">
    <div class="lines"><span>Box office opens one hour before every Portal Players production</span><span>Cash, debit, Mastercard &amp; Visa</span></div>
    <div class="util-right">
    <div class="contact"><a href="tel:2507231195">250-723-1195</a><a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a></div>
    </div>
  </div>
</div>
<header class="masthead">
  <div class="wrap">
    <a href="index.html" style="text-decoration:none"><div class="name">The Capitol Theatre</div>
    <div class="society">Portal Players Dramatic Society</div></a>
    <div class="ornament" aria-hidden="true">✦ &nbsp;Port Alberni · Since 1936&nbsp; ✦</div>
  </div>
  <div class="bulbs" aria-hidden="true"></div>
</header>
</div>
<div class="sticky-bar">
<div class="nav-strip"><div class="wrap">
    <form class="mini-news" action="{NEWS_URL}" method="post" target="_blank" aria-label="Newsletter signup">{NEWS_TRAP}
      <label for="mini-email">Subscribe to our Newsletter</label>
      <input id="mini-email" type="email" name="EMAIL" placeholder="you@example.com" required>
      <button type="submit">Sign up</button>
    </form>
    <a class="mini-news-link" href="#newsletter">Subscribe to our Newsletter</a>
</div></div>
<nav class="main sticky-nav" aria-label="Main">
  <ul>
    {''.join(links)}
  </ul>
</nav>
</div>
'''

FOOTER = f'''<section class="news" id="newsletter">
  <div class="wrap">
    <h2>Subscribe to our Newsletter</h2>
    <p>New shows, auditions and presales, straight to your inbox.</p>
    <form action="{NEWS_URL}" method="post" target="_blank">{NEWS_TRAP}
      <label>Email address<input type="email" name="EMAIL" placeholder="you@example.com" required></label>
      <button type="submit">Subscribe</button>
    </form>
  </div>
</section>
<footer>
  <div class="wrap">
    <div class="cols">
      <div><div class="h">The Capitol Theatre</div>4904 Argyle Street<br>Port Alberni, BC V9Y 1V7
        <div class="foot-map"><iframe title="Map showing The Capitol Theatre, 4904 Argyle Street, Port Alberni" src="https://www.google.com/maps?q=Capitol+Theatre,+4904+Argyle+Street,+Port+Alberni,+BC&amp;z=15&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
        <a href="{MAP_URL}" style="font-weight:700">Get directions →</a><a href="visit.html" style="font-weight:700">Plan your visit →</a></div>
      <div><div class="h">Box office</div>Opens one hour before every Portal Players production<br>250-723-1195<br><a href="mailto:capitoltheatre@shaw.ca" style="display:inline;padding:0">capitoltheatre@shaw.ca</a></div>
      <nav aria-label="About Portal Players"><div class="h">Portal Players</div><a href="portal-players.html">Who we are</a><a href="membership.html">Membership</a><a href="board.html">Board &amp; governance</a><a href="stages.html">STAGES Youth Theatre</a><a href="history.html">Our history</a><a href="helen-ford.html">Helen Ford</a><a class="soc-link" href="https://www.facebook.com/groups/10278245586"><svg class="soc" viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8.5" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 19.5c.6-3.3 3-5.2 6-5.2s5.4 1.9 6 5.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M15.8 5.6a3 3 0 0 1 0 5.8M17.6 14.6c1.7.7 2.9 2.4 3.3 4.9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>Members' Facebook group</a></nav>
      <nav aria-label="More"><div class="h">More</div><a href="tickets.html">Tickets</a><a href="get-involved.html">Volunteer &amp; donate</a><a href="sponsor.html">Sponsor our season</a><a href="rentals.html">Rent the theatre</a><a href="visit.html#contact">Contact us</a><a class="soc-link" href="https://www.facebook.com/CapitolTheatrePortAlberni"><svg class="soc" viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M15.5 7.5h-1.8c-1.6 0-2.4.9-2.4 2.5V12H9.5v2.6h1.8V21h2.8v-6.4h2.1l.4-2.6h-2.5v-1.6c0-.6.3-.9.9-.9h1.6z" fill="currentColor"/></svg>Facebook</a><a class="soc-link" href="https://www.instagram.com/at.the.capitol.theatre/"><svg class="soc" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.4" cy="6.6" r="1.2" fill="currentColor"/></svg>Instagram</a><a class="soc-link" href="https://www.youtube.com/@PortalPlayers"><svg class="soc" viewBox="0 0 24 24" aria-hidden="true"><rect x="1.8" y="5" width="20.4" height="14" rx="4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 8.9v6.2l5.4-3.1z" fill="currentColor"/></svg>YouTube</a></nav>
    </div>
    <div class="foot-extra">
    <a class="member-badge" href="https://www.theatrebc.org" target="_blank" rel="noopener">
      <img src="img/theatre-bc.png" alt="Theatre BC logo" width="72" height="72" loading="lazy">
      <span><b>Proud member of Theatre BC</b><small>Promoting the development of theatre in B.C. since 1932 · theatrebc.org</small></span>
    </a>
    </div>
    <div class="sponsor-band">
      <div class="sb-head">Thank you to our marquee sponsors</div>
      {sponsor_row_balanced()}
      <a class="sb-more" href="sponsor.html">Become a sponsor →</a>
    </div>
    <div class="legal">© Portal Players Dramatic Society · The Alberni Valley's community theatre · A registered charity and non-profit society that owns and operates The Capitol Theatre<br>Charitable registration no. 89081 5442 RR0001 · BC Society No. S-24357<div class="credit">Website created by <a href="https://www.pwapublishing.com" target="_blank" rel="noopener">PWA Publishing</a> and <a href="https://www.thegraphicsfactory.com" target="_blank" rel="noopener">The Graphics Factory</a></div></div>
  </div>
</footer>
'''

FILTER_JS = '''<script>
(function(){
  var btns=document.querySelectorAll('.filters button');
  btns.forEach(function(b){
    b.addEventListener('click',function(){
      var f=b.getAttribute('data-f');
      btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
      document.querySelectorAll('.event').forEach(function(e){
        e.style.display=(f==='all'||e.classList.contains(f))?'':'none';
      });
    });
  });
})();
</script>'''

import hashlib
CSS_VER = hashlib.sha1((open(os.path.join(HERE,'base.css')).read()).encode()).hexdigest()[:8]


import re as _re
def smarten(html_text):
    """Curly quotes and apostrophes in visible text only (not tags, scripts or styles)."""
    out=[]; skip=False
    for part in _re.split(r'(<[^>]+>)', html_text):
        if part.startswith('<'):
            low=part.lower()
            if low.startswith('<script') or low.startswith('<style'): skip=True
            elif low.startswith('</script') or low.startswith('</style'): skip=False
            out.append(part); continue
        if skip or not part: out.append(part); continue
        t=part.replace('&#39;',"'").replace('&quot;','"')
        t=_re.sub(r"(\w)'(\w)", "\\1\u2019\\2", t)          # apostrophes in words
        t=_re.sub(r"(^|[\s(\[\u2014\u2013-])'", "\\1\u2018", t)  # opening single
        t=t.replace("'", "\u2019")                                     # closing single / leftover
        t=_re.sub(r'(^|[\s(\[\u2014\u2013-])"', "\\1\u201c", t)  # opening double
        t=t.replace('"', "\u201d")                                     # closing double
        out.append(t)
    return ''.join(out)


import struct as _struct
_IMGSZ = {}
def _img_size(path):
    """(width, height) of a local JPEG/PNG/WebP/GIF, or None. Pure Python so the build needs no extra packages."""
    if path in _IMGSZ: return _IMGSZ[path]
    r = None
    try:
        with open(path, 'rb') as f: d = f.read(1 << 18)
        if d[:8] == b'\x89PNG\r\n\x1a\n': r = _struct.unpack('>II', d[16:24])
        elif d[:6] in (b'GIF87a', b'GIF89a'): r = _struct.unpack('<HH', d[6:10])
        elif d[:4] == b'RIFF' and d[8:12] == b'WEBP':
            k = d[12:16]
            if k == b'VP8X': r = (1 + int.from_bytes(d[24:27], 'little'), 1 + int.from_bytes(d[27:30], 'little'))
            elif k == b'VP8 ': w, h = _struct.unpack('<HH', d[26:30]); r = (w & 0x3fff, h & 0x3fff)
            elif k == b'VP8L': b = int.from_bytes(d[21:25], 'little'); r = ((b & 0x3fff) + 1, ((b >> 14) & 0x3fff) + 1)
        elif d[:2] == b'\xff\xd8':
            i = 2
            while i < len(d) - 9:
                if d[i] != 0xFF: i += 1; continue
                m = d[i+1]
                if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = _struct.unpack('>HH', d[i+5:i+9]); r = (w, h); break
                if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7: i += 2; continue
                i += 2 + _struct.unpack('>H', d[i+2:i+4])[0]
    except Exception:
        r = None
    _IMGSZ[path] = r
    return r

def add_img_sizes(doc):
    """Give every local <img> its intrinsic width/height so pages don't shift while images load."""
    def fix(m):
        tag = m.group(0)
        if ' width=' in tag or ' height=' in tag: return tag
        src = re.search(r'src="([^"]+)"', tag)
        if not src or '://' in src.group(1): return tag
        sz = _img_size(os.path.join(OUT, src.group(1).split('?')[0]))
        if not sz: return tag
        return tag.replace('<img ', f'<img width="{sz[0]}" height="{sz[1]}" ', 1)
    return re.sub(r'<img [^>]*>', fix, doc)

import re as _re
def clean_links(doc):
    """Link to pages without ".html" (e.g. visit.html#contact -> visit#contact; index.html -> ./)."""
    def fix(m):
        name, anchor = m.group(1), m.group(2) or ''
        return f'href="{"./" if name == "index" else name}{anchor}"'
    return _re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"', fix, doc)

STICK_JS = """<script>(function(){var b=document.querySelector('.sticky-bar');if(!b)return;function f(){document.documentElement.style.setProperty('--stick',Math.round(b.getBoundingClientRect().height)+'px');}f();addEventListener('resize',f);addEventListener('load',f);})();</script>"""

VIEW_JS = """<script>(function(){var re=/^img\\/[A-Za-z0-9_\\/.-]+\\.(jpe?g|png)(\\?v=[\\w-]+)?$/i;document.querySelectorAll('a[target="_blank"]').forEach(function(a){var h=a.getAttribute('href')||'';if(!re.test(h))return;var im=a.querySelector('img');var t=(im&&im.getAttribute('alt'))||(a.getAttribute('title')||'').replace(/\\s*\\((opens[^)]*)\\)\\s*$/,'');a.setAttribute('href','view.html?i='+encodeURIComponent(h)+(t?'&t='+encodeURIComponent(t):''));});})();</script>"""

def build_viewer():
    """A bare page that shows one clicked image, with a Back button that closes the tab (or goes back)."""
    doc = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Image · The Capitol Theatre</title>
<link rel="icon" href="favicon.ico" sizes="any">
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;700&display=swap" rel="stylesheet">
<style>
html,body{margin:0;background:#15131B;color:#F4EEE2;font-family:"Source Sans 3",system-ui,sans-serif}
.vbar{position:sticky;top:0;display:flex;align-items:center;gap:16px;padding:12px 16px;background:#1E1B26;border-bottom:2px solid #A3171C;z-index:2}
.vback{appearance:none;border:0;cursor:pointer;background:#A3171C;color:#fff;font:700 18px/1 "Source Sans 3",system-ui,sans-serif;padding:12px 20px;border-radius:6px;white-space:nowrap}
.vback:hover,.vback:focus-visible{background:#C21E24;outline:2px solid #F6D58E;outline-offset:2px}
.vcap{font-size:16px;opacity:.9;overflow:hidden;text-overflow:ellipsis}
.vimg{display:flex;justify-content:center;padding:20px 16px 40px}
.vimg img{display:block;max-width:100%;height:auto;box-shadow:0 6px 30px rgba(0,0,0,.6)}
.vmsg{padding:40px 16px;text-align:center}
.vmsg a{color:#F6D58E}
</style>
</head>
<body>
<div class="vbar"><button class="vback" type="button" id="vback">&larr; Back</button><span class="vcap" id="vcap"></span></div>
<div class="vimg" id="vimg"></div>
<script>(function(){
var q=new URLSearchParams(location.search),i=q.get('i')||'',t=q.get('t')||'';
var ok=/^img\\/[A-Za-z0-9_\\/.-]+\\.(jpe?g|png)(\\?v=[\\w-]+)?$/i.test(i)&&i.indexOf('..')<0;
var box=document.getElementById('vimg');
if(ok){var im=document.createElement('img');im.src=i;im.alt=t||'Image';box.appendChild(im);if(t){document.getElementById('vcap').textContent=t;document.title=t+' · The Capitol Theatre';}}
else{box.className='vmsg';box.innerHTML='This image could not be found. <a href="./">Go to the home page</a>.';}
function back(){try{window.close();}catch(e){}setTimeout(function(){if(history.length>1)history.back();else location.href='./';},300);}
document.getElementById('vback').addEventListener('click',back);
addEventListener('keydown',function(e){if(e.key==='Escape')back();});
})();</script>
</body>
</html>
'''
    open(os.path.join(OUT, 'view.html'), 'w').write(doc)

# Visitor counts (GoatCounter: no cookies, no personal data); live site only, so test-site visits aren't counted
GOATCOUNTER = '' if NOINDEX else '\n<script data-goatcounter="https://portalplayers.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'

# Website forms post to send.php on the live host (emails capitoltheatre@shaw.ca); used by both the test and live builds
FORM_ACTION = 'https://atthecapitol.org/send.php'
FORM_JS = "<noscript><p style='font-size:14px'>This form needs JavaScript turned on. You can also email us at <a href='mailto:capitoltheatre@shaw.ca'>capitoltheatre@shaw.ca</a>.</p></noscript><script>document.querySelectorAll('form input[name=t]').forEach(function(i){if(!i.value)i.value=Date.now();});</script>"

def page(fname, title, desc, active, body, js='', base=False, image=None, jsonld=None):
    url = SITE_URL + ('' if fname == 'index.html' else fname[:-5])
    is404 = fname == '404.html'
    hidden = is404 or fname in UNLISTED
    canon = '' if (NOINDEX or hidden) else '\n<link rel="canonical" href="' + url + '">'
    robots = ROBOTS_META or ('\n<meta name="robots" content="noindex, nofollow">' if fname in UNLISTED else '\n<meta name="robots" content="noindex">' if is404 else '')
    desc = html.unescape(re.sub(r'<[^>]+>', '', desc))
    img = SITE_URL + (image or 'img/opening-day-1936.jpg')
    social = (f'\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="The Capitol Theatre">'
              f'\n<meta property="og:title" content="{E(html.unescape(title))}">\n<meta property="og:description" content="{E(desc)}">'
              f'\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{img}">'
              f'\n<meta name="twitter:card" content="summary_large_image">') if not is404 else ''
    icons = '\n<link rel="icon" href="favicon.ico" sizes="any">\n<link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png">\n<link rel="apple-touch-icon" href="img/apple-touch-icon.png">'
    ld = ''.join('\n<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>' for x in (jsonld or []))
    basetag = f'\n<base href="{SITE_BASE}">' if base else ''
    doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{robots}{basetag}
<title>{title}</title>{canon}
<meta name="description" content="{E(desc)}">{social}{icons}{ld}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@800;900&family=Cinzel:wght@500;700;800&family=Libre+Caslon+Text:ital,wght@0,400;0,700;1,400&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css?v={CSS_VER}">
</head>
<body>
{header(active)}
<main id="content">
{body}
</main>
{FOOTER}
{STICK_JS}{HASH_JS}{VIEW_JS}
{js}{GOATCOUNTER}
</body>
</html>
'''
    open(os.path.join(OUT, fname), 'w').write(add_img_sizes(clean_links(smarten(doc))))

def page_head(eyebrow, h1, sub='', crumbs=None, bg=True):
    c = ''
    if crumbs:
        c = '<div class="crumbs"><a href="index.html">Home</a>' + ''.join(
            f' / <a href="{h}">{t}</a>' if h else f' / {t}' for h, t in crumbs) + '</div>'
    bgimg = '<img class="bg" src="img/opening-day-1936.jpg" alt="" aria-hidden="true"><div class="shade" aria-hidden="true"></div>' if bg else ''
    s = f'<p class="sub">{sub}</p>' if sub else ''
    return f'''<section class="page-head">{bgimg}<div class="wrap">{c}<div class="eyebrow">{eyebrow}</div><h1>{h1}</h1>{s}</div></section>'''

def tag(kind):
    return '<span class="tag tag-pp">Portal Players Presents</span>' if kind == 'pp' else '<span class="tag tag-live">Live at the Capitol</span>'

def event_row(ev):
    btn = 'btn-solid' if ev['kind'] == 'pp' else 'btn-line'
    age = f' <span class="age">19+</span>' if ev['age'] == '19+ only' else (f' <span class="age">18+</span>' if ev['age'].startswith('18+') else '')
    return f'''      <li class="event {ev['kind']}">
        <div class="date"><span class="m">{ev['mon']}</span><span class="d">{ev['day']}</span><span class="r">{ev['range']}</span></div>
        <a class="thumb {ev.get('list_thumb', ev['thumb'])}" href="show-{ev['slug']}.html" tabindex="-1" aria-hidden="true"><img src="{ev.get('list_img', ev['img'])}" alt="{E(_plain(ev['title']))} poster" loading="lazy"></a>
        <div class="info">{tag(ev['kind'])}<h3><a href="show-{ev['slug']}.html" style="color:inherit;text-decoration:none">{ev['title']}</a>{age}</h3><div class="meta">{ev['meta']}</div></div>
        <a class="btn {btn}" href="show-{ev['slug']}.html">{'Details' if ev.get('no_tix') else 'Tickets &amp; info'}</a>
      </li>'''

def events_block(head_html):
    rows, prev = [], None
    for e in UPCOMING:
        yr = re.findall(r'(?:19|20)\d\d', e['long'])[-1]
        if prev and yr != prev:   # year divider when the list crosses into a new year
            rows.append(f'      <li class="ev-year" aria-hidden="true"><span>{yr}</span></li>')
        rows.append(event_row(e)); prev = yr
    rows = '\n'.join(rows)
    return f'''<section class="block" id="whats-on">
  <div class="wrap">
    <div class="head">
      {head_html}
      <div class="filters" role="group" aria-label="Filter shows">
        <button type="button" aria-pressed="true" data-f="all">All shows</button>
        <button type="button" aria-pressed="false" data-f="pp">Portal Players productions</button>
        <button type="button" aria-pressed="false" data-f="live">Visiting shows</button>
      </div>
    </div>
    <ol class="events">
{rows}
    </ol>
  </div>
</section>'''

SEASON_BLOCK = f'''<section class="season" id="season">
  <div class="wrap">
    <div class="eyebrow">Portal Players Presents · 2026–27 Season</div>
    <h2>Three shows. One great season.</h2>
    <p class="lead">Your neighbours, on our own stage: three productions made by Alberni Valley volunteers this season.</p>
    <div class="trio">
      <a class="play" href="show-pen-pals.html" style="text-decoration:none"><div class="art"><img src="img/pen-pals.jpg" alt="Pen Pals Canadian premiere poster" style="width:100%;height:100%;margin:0;object-fit:cover;object-position:top"></div><h3>Pen Pals</h3><p>Canadian premiere · November 13 – 28, 2026 · Thank you for coming!</p></a>
      <a class="play c2" href="show-golden-anniversaries.html" style="text-decoration:none"><div class="art"><img src="img/season-pass.jpg" alt="The Golden Anniversaries artwork: a cake topped with a gold 50"></div><h3>The Golden Anniversaries</h3><p>February 4 – 20, 2027 · 2:00 PM matinee Saturday, February 13</p></a>
      <a class="play c3" href="show-lips-together-teeth-apart.html" style="text-decoration:none"><div class="art"><img src="img/season-pass.jpg" alt="Lips Together, Teeth Apart artwork: two stacked teacups"></div><h3>Lips Together, Teeth Apart</h3><p>April 15 – May 1, 2027</p></a>
    </div>
    <div class="stub">
      <div class="price"><span>Tickets</span><strong>$30</strong></div>
      <div class="terms">
        <p>Per person, per production. Tickets for <em>The Golden Anniversaries</em> and <em>Lips Together, Teeth Apart</em> are on sale now.</p>
        <div class="actions"><a class="btn btn-solid" href="show-golden-anniversaries.html">The Golden Anniversaries</a><a class="btn btn-line" href="show-lips-together-teeth-apart.html">Lips Together, Teeth Apart</a></div>
      </div>
    </div>
  </div>
</section>'''

NEWS_STRIP = f'''<section class="news-strip" aria-label="Newsletter signup">
  <div class="wrap">
    <div class="ns-text"><h2>Subscribe to our Newsletter</h2><p>New shows, auditions and presales, straight to your inbox.</p></div>
    <form action="{NEWS_URL}" method="post" target="_blank">{NEWS_TRAP}
      <label for="strip-email" class="sr-only">Email address</label>
      <input id="strip-email" type="email" name="EMAIL" placeholder="Your email" required>
      <button type="submit">Subscribe</button>
    </form>
  </div>
</section>
<div class="ns-float" aria-hidden="true" inert>
  <form class="wrap" action="{NEWS_URL}" method="post" target="_blank">{NEWS_TRAP}
    <label for="float-email"><span class="nf-long">Subscribe to our Newsletter</span><span class="nf-short">Newsletter</span></label>
    <input id="float-email" type="email" name="EMAIL" placeholder="Your email" required>
    <button type="submit">Subscribe</button>
  </form>
</div>'''

SPONSOR_STICK_JS = """<script>
(function(){
  var sp=document.querySelector('.sp-home'), wrap=document.querySelector('.sp-stick-wrap'), bar=document.querySelector('.sticky-bar');
  if(!sp||!wrap) return;
  var head=sp.querySelector('.sb-head'), ticking=false, stuck=false, full=0;
  function update(){
    ticking=false;
    var barB=bar?Math.max(0,bar.getBoundingClientRect().bottom):0;
    var hs=getComputedStyle(head), hh=head.offsetHeight+parseFloat(hs.marginBottom||0);
    var top=Math.round(barB);                          /* sit just under the menu bar, heading included */
    if(sp.style.top!==top+'px') sp.style.top=top+'px';
    var r=sp.getBoundingClientRect(), w=wrap.getBoundingClientRect();
    var now=r.top<=top+1;                               /* stuck (or being pushed off by the newsletter section) */
    if(now!==stuck){stuck=now;sp.classList.toggle('is-stuck',now);}
    if(sp.classList.contains('sp-top')){               /* home: shrink gradually to ~50% over the first 220px of scrolling once stuck */
      var start=w.top+window.scrollY-top, p=Math.min(1,Math.max(0,(window.scrollY-start)/220));
      p=p*p*(3-2*p);                                    /* ease in and out */
      if(p===0){ sp.style.setProperty('--p',0); sp.style.marginBottom=''; full=sp.offsetHeight; }
      else { if(!full){ sp.style.setProperty('--p',0); full=sp.offsetHeight; }
             sp.style.setProperty('--p',p.toFixed(3)); sp.style.marginBottom=(full-sp.offsetHeight)+'px'; }  /* keep the page from shifting */
    }
  }
  function req(){ if(!ticking){ticking=true;requestAnimationFrame(update);} }
  window.addEventListener('scroll',req,{passive:true});
  window.addEventListener('resize',function(){full=0;req();});
  window.addEventListener('load',function(){full=0;req();});
  update();
})();
</script>"""

STRIP_JS = '''<script>
(function(){
  var band=document.querySelector('.news-strip'), fl=document.querySelector('.ns-float'),
      bar=document.querySelector('.sticky-bar'), ns=document.querySelector('.nav-strip');
  if(!band||!fl||!bar||!ns) return;
  var on=false, ticking=false;
  function update(){
    ticking=false;
    fl.style.height=ns.offsetHeight+'px';
    var past=band.getBoundingClientRect().bottom < bar.getBoundingClientRect().bottom;
    var show=past;
    if(show!==on){
      on=show;
      fl.classList.toggle('show',show);
      if(show){fl.removeAttribute('aria-hidden');fl.removeAttribute('inert');}
      else{fl.setAttribute('aria-hidden','true');fl.setAttribute('inert','');}
    }
  }
  function req(){ if(!ticking){ticking=true;requestAnimationFrame(update);} }
  window.addEventListener('scroll',req,{passive:true});
  window.addEventListener('resize',req);
  update();
})();
</script>'''

SP = 'Partner with Portal Players and turn our promotion into your promotion. Six partnership packages, from $120 for individuals to $3,000+ for businesses, with season tickets, logos, programme ads and more.'
INVOLVE_BLOCK = f'''<section class="block" id="involve">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Every seat, light and curtain is volunteer-powered</div><h2>Keep the lights on</h2></div></div>
    <div class="trio-text">
      <div><div class="n">I</div><h3>Become a member</h3><p>Join Portal Players Dramatic Society, vote at the AGM and be first to hear about auditions.</p><a href="membership.html">Join Portal Players →</a></div>
      <div><div class="n">II</div><h3>Volunteer</h3><p>Act, direct, run lights and sound, build sets or welcome the audience at front of house. No experience needed.</p><a href="get-involved.html#volunteer">Find your role →</a></div>
      <div><div class="n">III</div><h3>Sponsor Our Season</h3><p>{SP}</p><a href="sponsor.html">See partnership packages →</a></div>
      <div><div class="n">IV</div><h3>Donate</h3><p>Portal Players is a registered charity. Your gift keeps a 90-year-old building alive, and we issue official tax receipts.</p><a href="get-involved.html#donate">Give today →</a></div>
    </div>
  </div>
</section>'''

VISIT_BOX = f'''<div class="box dark">
  <div class="eyebrow" style="color:var(--amber)">Plan your visit</div>
  <dl>
    <dt>Where</dt><dd>4904 Argyle Street, Port Alberni</dd>
    <dt>Box office</dt><dd>Opens one hour before every Portal Players production. Cash, debit, Mastercard &amp; Visa.</dd>
    <dt>Parking</dt><dd>Street parking on Argyle Street, 4th Avenue and nearby streets</dd>
    <dt>Access</dt><dd>Ramp to the main lobby doors on Argyle Street</dd>
    <dt>Call</dt><dd><a href="tel:2507231195">250-723-1195</a></dd>
  </dl>
  <a href="visit.html"><b>More visitor info →</b></a>
</div>'''

# ------------------------------------------------------------------ pages
GIFT_FEATURE = f'''<section class="gift-c" id="gift-certificates" aria-labelledby="gift-h">
  <div class="wrap">
    <div class="gc-card" aria-hidden="true"><div class="gc-in"><span class="gc-k">Portal Players</span><b>Gift Certificate</b><span class="gc-s">Admit: someone lovely</span></div></div>
    <div class="gc-copy">
      <div class="eyebrow">Portal Players gift certificates</div>
      <h2 id="gift-h">Give a night at the theatre</h2>
      <p>You choose the amount, they choose the play. Pick $25 to $500 or an amount of your own, add a personal message, and we can email it straight to the lucky recipient.</p>
      <p class="gc-terms">Good for tickets to Portal Players' own productions only, not visiting shows or rentals. Concession and bar not included.</p>
    </div>
    <a class="btn btn-amber" href="{GIFT_URL}">Buy a gift certificate</a>
  </div>
</section>'''

def build_home():
    def _clock(t):
        return (t.strftime('%I:%M %p').lstrip('0')) if t else ''
    def _next_date(e):   # the next performance on or after today
        f = [d for d in e['perf_d'] if d >= TODAY]
        return f[0] if f else max(e['start_d'], TODAY)
    # skip_hero=True on an event keeps it out of the home page ticket
    nxt = min([e for e in UPCOMING if not e.get('skip_hero')] or UPCOMING, key=_next_date) if UPCOMING else None
    ticket = ''
    if nxt:
        lbl = ('Next on stage · ' if nxt is min(UPCOMING, key=_next_date) else 'Coming up · ') + ('Portal Players presents' if nxt['kind'] == 'pp' else 'Live at the Capitol')
        tm = re.sub(r'\s*(evenings)?\s*([(·<].*)?$', '', nxt['time']).strip()
        perfs = [(d, t) for d, t in zip(nxt['perf_d'], nxt['perf_t']) if d >= TODAY]
        also = ''
        if perfs:                      # a run with known dates: show the next performance, list the rest
            nd, nt = perfs[0]; mon, day = nd.strftime('%b'), str(nd.day)
            rest = perfs[1:]
            if rest:
                bits = []
                if rest[0][0] == nd:   # a second show the same day (matinee then evening)
                    bits.append((_clock(rest[0][1]) if rest[0][1] else tm) + ' that evening')
                    rest = rest[1:]
                groups = []
                for d, t in rest:
                    lab = str(d.day) + (f' ({_clock(t)} matinee)' if t else '')
                    if groups and groups[-1][0] == (d.year, d.month):
                        if groups[-1][1][-1].split(' ')[0] == str(d.day):   # second show the same day
                            groups[-1][1][-1] = groups[-1][1][-1].rstrip(')') + ' &amp; ' + (_clock(t) if t else tm) + ' evening)'
                            continue
                        groups[-1][1].append(lab)
                    else: groups.append([(d.year, d.month), [lab]])
                bits += [_dt.date(y, m, 1).strftime('%B') + ' ' + (', '.join(ds[:-1]) + ' &amp; ' + ds[-1] if len(ds) > 1 else ds[0]) for (y, m), ds in groups]
                also = '<span class="also">Also ' + '; '.join(bits) + '</span>' if bits else ''
            else:
                also = '<span class="also">Final performance</span>'
            when = nd.strftime('%A') + ' · ' + (_clock(nt) + ' matinee' if nt else tm)
        elif nxt['start_d'] < TODAY:   # mid-run, performance dates not listed: show the closing date
            mon, day = 'Until ' + nxt['end_d'].strftime('%b'), str(nxt['end_d'].day)
            when = 'Now playing · ' + tm
        else:
            mon, day = nxt['mon'], nxt['day']
            when = nxt['start_d'].strftime('%A') + ' · ' + tm
        ticket = f'''    <div class="ticket">
      <div class="top-part">
        <div class="lbl">{lbl}</div>
        <img src="{nxt.get('hero_img') or nxt.get('list_img', nxt['img'])}"{' class="full"' if nxt.get('hero_img') else ''} alt="{E(nxt['alt'])}">
      </div>
      <div class="bottom-part">
        <div class="d"><small>{mon.upper()}</small>{day}</div>
        <div class="t"><b>{nxt['title']}</b><span>{when}{'' if nxt['kind'] == 'pp' else ' · ' + nxt['presenter']}</span>{also}</div>
        <a class="btn btn-solid" href="show-{nxt['slug']}.html">{'Details' if nxt.get('no_tix') else 'Get tickets'}</a>
      </div>
    </div>'''
    HOME_VIDEO = next((video_block(e) for e in UPCOMING if video_block(e)), '')
    body = f'''<section class="hero-c">
  <img class="bg" src="img/opening-day-1936.jpg" alt="" aria-hidden="true">
  <div class="shade" aria-hidden="true"></div>
  <div class="wrap">
    <div class="copy">
      <div class="eyebrow">4904 Argyle Street · Port Alberni</div>
      <h1>Live on Argyle Street <em>since 1936.</em></h1>
      <p class="lede">This historic former movie theatre is now home of the performing arts, owned and operated by <strong>Portal Players Dramatic Society</strong>. Our team of volunteers produce and perform plays and musicals at The Capitol Theatre. When we're not on stage with our own productions, doors are open to touring acts, concerts and local events.</p>
      <div class="ctas">
        <a class="btn btn-amber" href="whats-on.html">See what's on</a>
        <a class="btn btn-ghost" href="season.html">See our 2026–27 season</a>
      </div>
    </div>
{ticket}
  </div>
</section>
{GIFT_FEATURE}
{ccc_promo()}
{HOME_VIDEO}
<div class="sp-stick-wrap">
<section class="sp-home sp-top" aria-label="Marquee sponsors"><div class="wrap"><div class="sp-band-page"><div class="sb-head">Thank you to our marquee sponsors</div><div class="sb-row">{''.join(sponsor_logo(x) for x in SPONSORS)}</div></div></div></section>
{SANTA_NOTICE}
{SANTA_FEATURE}
{NOTEBOOK_GIFT}
<section class="ways" aria-label="Who we are">
  <div class="wrap">
    <div class="way">
      <span class="tag tag-pp">Portal Players Presents</span>
      <h2>Our own plays &amp; musicals</h2>
      <p>Made right here by Alberni Valley volunteers: actors, directors, designers and crew. This is who we are, and it's been happening since 1978.</p>
      <a href="season.html"><b>See this season's productions →</b></a>
    </div>
    <div class="way">
      <span class="tag tag-live">Live at the Capitol</span>
      <h2>Touring shows &amp; rentals</h2>
      <p>Concerts, comedy, tribute acts and community events booked into our theatre. Every ticket helps Portal Players keep this historic 1936 theatre open.</p>
      <a href="rentals.html"><b>Book the theatre →</b></a>
    </div>
  </div>
</section>

{CREW_NOTICE}
<section class="past-nudge nudge-pair" aria-label="More from Portal Players"><div class="wrap">
  <p class="np-withlogo"><img src="img/ppds-logo-sm.jpg" alt="Portal Players Dramatic Society" width="160" height="233"><span class="np-body"><span class="np-k">Since 1978</span>Want to see how far we&#39;ve come? <a href="history.html#past-seasons">Check our list of previous shows, events and festivals here →</a></span></p>
  <p class="np-withlogo"><img src="img/stages-badge-sm.png" alt="Stages Youth Theatre" width="120" height="120"><span class="np-body"><span class="np-k">Ages 5 and up</span>Our after-school STAGES Youth Theatre program <a href="stages.html">Learn more about STAGES here →</a></span></p>
</div></section>
{AUDITION_NOTICE}
{events_block('<div><div class="eyebrow">Coming up</div><h2>What&#39;s On</h2></div>')}

{SEASON_BLOCK}

{NEWS_STRIP}

{INVOLVE_BLOCK}

<section class="block history" id="history">
  <div class="wrap">
    <figure>
      <img src="img/opening-day-1936.jpg" alt="The Capitol Theatre on opening day, May 11, 1936" width="1260" height="1562" loading="lazy">
      <figcaption>Opening day, May 11, 1936. Photo: A. Joseph Clegg, courtesy of the Alberni Valley Museum.</figcaption>
    </figure>
    <div class="copy">
      <div class="eyebrow">Our story</div>
      <h2>90 years of curtain calls</h2>
      <ol class="timeline">
        <li><b>1936</b>The Capitol opens on May 11 with Humphrey Bogart in <em>The Petrified Forest</em>: 450 seats, air conditioning and a chesterfield in the foyer.</li>
        <li><b>1978</b>Twenty locals meet in the North Island College gym and found Portal Players.</li>
        <li><b>1989</b>Portal Players buy the Capitol. Eight months and $150,000 in grants, donations and volunteer sweat later, it reopens with <em>Something's Afoot</em>.</li>
      </ol>
      <div class="facts">
        <div><strong>230</strong>seats today</div>
        <div><strong>1989</strong>volunteer-owned since</div>
        <div><strong>100%</strong>volunteer-run</div>
      </div>
      <p style="margin:24px 0 0"><a href="history.html"><b>Read the full history →</b></a></p>
    </div>
  </div>
</section>

<section class="block" id="rent">
  <div class="wrap duo">
    <div class="panel">
      <div class="eyebrow">Rentals</div>
      <h2>Put your name on the marquee</h2>
      <p>Concerts, recitals, film nights, memorials and touring shows. Stage, lighting, sound and 230 seats in downtown Port Alberni.</p>
      <a class="btn btn-solid" style="align-self:flex-start;margin-top:8px" href="rentals.html">Request a booking</a>
    </div>
    <div class="panel">
      <div class="shop">
        <img src="img/notebook-cover.jpg" alt="The Capitol Theatre Lined Notebook cover, showing the theatre on opening day in 1936" loading="lazy">
        <div class="t">
          <div class="eyebrow">Fundraiser</div>
          <h2>Capitol Theatre notebooks</h2>
          <p>The 1936 opening-day photo on a 120-page lined journal. $10 from every copy goes to Portal Players.</p>
          <div style="display:flex;flex-wrap:wrap;gap:16px"><a href="https://geni.us/CapitolTheatreLetter1"><b>Large, 8.5 × 11 →</b></a><a href="https://geni.us/CapitolTheatreState1"><b>Small, 5.5 × 8.5 →</b></a></div>
        </div>
      </div>
    </div>
  </div>
</section>
</div>'''
    page('index.html', 'The Capitol Theatre · Live Theatre in Port Alberni, BC', "Port Alberni's historic 1936 Capitol Theatre: plays, musicals, concerts and comedy on Argyle Street. Home of Portal Players Dramatic Society. See what's on.", '', body, FILTER_JS + STRIP_JS + SPONSOR_STICK_JS, jsonld=[THEATRE_LD, SOCIETY_LD] + [x for e in UPCOMING for x in event_ld(e)])

def build_whats_on():
    body = page_head('Calendar', "What's On", 'Every show at The Capitol Theatre, in date order. Red marks our own Portal Players productions; outlined tags are touring acts and rentals.', [(None, "What's On")])
    body += '\n' + events_block(f'<div><div class="eyebrow">2026–27</div><h2>Upcoming shows</h2><p style="margin:8px 0 0;font-size:16px;color:var(--ink-2)">Prefer a calendar? <a href="{GCAL_URL}">Open the theatre&#39;s Google Calendar</a>.</p></div>')
    if PAST:
        rows = '\n'.join(f'''      <li class="past-ev"><span class="pe-date">{e["long"]}</span><a href="show-{e['slug']}.html">{e['title']}</a><span class="pe-by">{'Portal Players' if e['kind'] == 'pp' else e['presenter']}</span></li>''' for e in PAST)
        y = SEASON_START.year
        body += f'''
<section class="block" style="padding-top:0" id="previous">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">{y}–{str(y+1)[2:]} season</div><h2>Previous events</h2></div><a href="history.html#past-seasons"><b>Portal Players past seasons →</b></a></div>
    <ol class="past-events">
{rows}
    </ol>
  </div>
</section>'''
    page('whats-on.html', "What's On · The Capitol Theatre, Port Alberni", 'Upcoming plays, concerts, comedy and events at The Capitol Theatre in Port Alberni, BC, with dates, ticket prices and links to buy tickets for every show.', 'whats-on.html', body, FILTER_JS, jsonld=[x for e in UPCOMING for x in event_ld(e)])

def build_shows():
    for i, ev in enumerate(EVENTS):
        if 'crop' in ev['thumb']:
            cls = ev['thumb'].replace('crop', '').strip()
            poster = f'<div class="crop-box {cls}"><img src="{ev["img"]}" alt="{E(ev["alt"])}"></div>'
        else:
            poster = f'<img src="{ev["img"]}" alt="{E(ev["alt"])}">'
        if ev.get('poster_link'):   # show-page poster opens a larger copy in the image viewer
            poster = f'<a href="{ev["poster_link"]}" target="_blank" title="Open the poster larger">{poster}</a>'
        pp = ev['kind'] == 'pp'
        tix_href = ev['tix']
        btn_text = 'Buy tickets'
        via = f'<small>Secure checkout via {ev["tixvia"]}</small>' if ev['tixvia'] else ''
        extra_btn = ''
        tag_html = tag(ev['kind'])
        by = ev.get('by') or 'A Portal Players Dramatic Society production' if pp else f'Presented by {ev["presenter"]}'
        age = f'<p><strong>Age:</strong> {ev["age"]}</p>' if ev['age'] else ''
        blurb = ev.get('extra_html', '') + ''.join(f'<p>{b if not b.startswith("[") else "<span class=ph>"+b+"</span>"}</p>' for b in ev['blurb'])
        if ev.get('lineup'):   # performer photos and short bios: (image, name, bio)
            blurb += '<h3>The comedians</h3><ul class="lineup">' + ''.join(
                f'<li><img src="{im}" alt="{E(n)}" loading="lazy"><div><strong>{n}</strong><p>{b}</p></div></li>' for im, n, b in ev['lineup']) + '</ul>'
        ended = ev['end_d'] < TODAY
        perf_html = ''
        if ev['perf_d']:
            base_t = re.sub(r'\s*(evenings)?\s*([(·<].*)?$', '', ev['time']).strip()
            if not re.search(r'\d', base_t): base_t = ''
            li = ''.join(f'<li{" class=mat" if t else ""}><span>{d.strftime("%a")}</span> {d.strftime("%b")} {d.day}{(" · " + t.strftime("%I:%M %p").lstrip("0") + " <b>matinee</b>") if t else (" · " + base_t if base_t else "")}</li>' for d, t in zip(ev['perf_d'], ev['perf_t']))
            perf_html = f'<h3 class="perf-h">Performances</h3><ul class="perfs">{li}</ul>'
        ctas = (f'<div class="ended"><strong>This show has ended.</strong> Thank you to everyone who came out. <a href="whats-on.html">See what’s on now →</a></div>' if ended else
                f'<div class="ended">{ev.get("nt_note", "<strong>No tickets needed.</strong> Just drop in. Admission is by donation: pay what you can.")}</div>' if ev.get('no_tix') else
                f'<div class="ended"><strong>This show has ended.</strong> Thank you to everyone who came out. <a href="whats-on.html">See what’s on now →</a></div>' if ended else
                f'<div class="ctas">\n        <a class="btn btn-amber" href="{tix_href}">{btn_text}</a>{extra_btn}\n        {via}\n      </div>' if tix_href else
                ('<div class="ended"><strong>Online tickets coming soon.</strong> Ticket sales will open here shortly.</div>' if ev.get('price') and ev['price'] != 'Coming soon' else '<div class="ended"><strong>Tickets coming soon.</strong> Show times and ticket details will be posted here shortly.</div>'))
        others = [e for e in UPCOMING if e is not ev and e['start_d'] >= ev['start_d']][:3] or [e for e in UPCOMING if e is not ev][:3]
        more = '\n'.join(event_row(e) for e in others)
        crew = ('<p class="crew-link"><strong>Urgent, volunteers needed:</strong> <em>Christmas Crisis at the Capitol</em> needs a props person and someone to work backstage. Please contact Liane at <a href="mailto:fitz@shaw.ca?subject=Christmas%20Crisis%20volunteer%20(props%20%2F%20backstage)">fitz@shaw.ca</a>.</p>' if ev['slug']=='christmas-crisis' and CREW_CALL else '')
        host_note = '' if pp else '<div class="note">This is a visiting show booked into The Capitol Theatre. Tickets, pricing and refunds are handled by the presenter. Every ticket helps Portal Players keep this historic 1936 theatre open.</div>'
        gift = '\n' + GIFT_FEATURE if pp and not ended and not ev.get('no_tix') else ''   # our own upcoming shows only
        body = f'''<section class="show-hero">
  <div class="wrap">
    <div class="poster">{poster}</div>
    <div class="details">
      <div class="crumbs"><a href="index.html">Home</a> / <a href="whats-on.html">What's On</a> / {ev['title']}</div>
      {tag_html}
      <h1>{ev['title']}</h1>
      <div class="by">{by}</div>
      <dl class="facts-row">
        <div><dt>Date</dt><dd>{ev.get('long_html', ev['long'])}</dd></div>
        <div><dt>Time</dt><dd>{ev['time']}</dd></div>
        <div><dt>{'Admission' if ev.get('no_tix') else 'Tickets'}</dt><dd>{ev['price']}</dd></div>
      </dl>
      {ctas}
    </div>
  </div>
</section>{gift}
{video_block(ev, True)}
<section class="block">
  <div class="wrap layout">
    <div class="main prose">
      <h2>{'About the event' if ev.get('no_tix') else 'About the show'}</h2>
      {blurb}
      {perf_html}
      {age}
      {crew}
      {host_note}
    </div>
    <aside class="stack">{VISIT_BOX}</aside>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Also coming up</div><h2>More at the Capitol</h2></div><a href="whats-on.html"><b>All shows →</b></a></div>
    <ol class="events">
{more}
    </ol>
  </div>
</section>'''
        page(f'show-{ev["slug"]}.html', f'{ev["title"]} · {short_dates(ev)} · Capitol Theatre, Port Alberni', show_desc(ev), 'whats-on.html', body,
             image=ev.get('share', ev['img']), jsonld=event_ld(ev))

def build_season():
    body = page_head('Portal Players Presents', 'Our 2026–27 Season', 'Three productions made by Alberni Valley volunteers, on our own stage.', [(None, 'Our Season')])
    body += '\n' + SEASON_BLOCK + '\n' + GIFT_FEATURE.replace('class="gift-c"', 'class="gift-c gc-dark"') + f'''
<section class="block">
  <div class="wrap layout">
    <div class="main prose">
      <h2>Tickets</h2>
      <p>Tickets are <strong>$30 per person, per production</strong>, and evening performances start at <strong>7:30 PM</strong>. <em>The Golden Anniversaries</em> adds a 2:00 PM matinee on Saturday, February 13. See <a href="tickets.html">Tickets</a> for all the ways to buy.</p>
      <h2>How our season is chosen</h2>
      <p>Portal Players plans each season about a year ahead. Production proposals are reviewed every February for the following season. Want to direct or pitch a show? <a href="get-involved.html#propose">Find out how</a>.</p>
    </div>
    <aside class="stack">
      {VISIT_BOX}
    </aside>
  </div>
</section>'''
    page('season.html', 'Our 2026–27 Season · Portal Players, Port Alberni', 'Portal Players’ 2026–27 season at The Capitol Theatre, Port Alberni: Pen Pals, The Golden Anniversaries and Lips Together, Teeth Apart.', 'season.html', body, image='img/season-pass.jpg')

def build_tickets():
    rows = ''
    for ev in UPCOMING:
        where = ev.get('nt_where', 'By donation at the door') if ev.get('no_tix') else 'Single tickets' if ev['kind'] == 'pp' else ev['tixvia'] or 'Presenter'
        href = ev['tix'] or f'show-{ev["slug"]}.html'
        rows += f'<tr><td><b>{ev["title"]}</b><br><span style="font-size:15px;color:var(--ink-2)">{ev["long"]}</span></td><td>{"Portal Players" if ev["kind"]=="pp" else "Visiting show"}</td><td>{where}</td><td><a href="{href}">{'Buy →' if ev['tix'] else 'Details →' if ev.get('no_tix') else 'Coming soon →'}</a></td></tr>'
    body = page_head('Box office', 'Tickets', 'Our own productions are sold by Portal Players. Visiting shows are sold by each presenter. Here is where to buy every show.', [(None, 'Tickets')])
    body += f'''
<section class="block">
  <div class="wrap layout">
    <div class="main">
      <div class="cards two">
        <div class="box"><span class="tag tag-pp">Portal Players Presents</span><h3>Our own productions</h3><p>Tickets for our season productions are $30 per person, per production, with evening shows at 7:30 PM. <em>Christmas Crisis at the Capitol</em> is $20 for adults and $10 for children. Buy online through ThunderTix or at the box office.</p><a class="btn btn-solid" href="season.html">See our season</a></div>
        <div class="box"><span class="tag tag-live">Live at the Capitol</span><h3>Visiting shows</h3><p>Concerts, comedy and touring acts sell tickets through their own ticket sites. Prices and policies are set by the presenter.</p><a class="btn btn-line" href="whats-on.html">Browse visiting shows</a></div>
      </div>
      <div class="box" id="gift-certificates" style="margin-top:22px"><span class="tag tag-pp">Portal Players Presents</span><h3>Gift certificates</h3><p>Give someone a night at the theatre and let them pick the play. Choose $25, $50, $100, $200, $500 or an amount of your own, add a personal message, and we can email it straight to the lucky recipient. Good for tickets to Portal Players' own productions only, not visiting shows or rentals. Concession and bar not included.</p><a class="btn btn-solid" href="{GIFT_URL}">Buy a gift certificate</a></div>
      <h2 style="font-size:34px;margin:52px 0 18px">Every show, where to buy</h2>
      <div class="table-box"><table class="people">
        <thead><tr><th scope="col">Show</th><th scope="col">Type</th><th scope="col">Sold by</th><th scope="col">Buy</th></tr></thead>
        <tbody>{rows}</tbody>
      </table></div>
      <div class="note">At the door: the box office opens one hour before every Portal Players production and takes cash, debit, Mastercard and Visa. For visiting shows, check the presenter's ticket site for door times.</div>
    </div>
    <aside class="stack">{VISIT_BOX}</aside>
  </div>
</section>'''
    page('tickets.html', 'Tickets · The Capitol Theatre, Port Alberni', 'How to buy tickets for every show at The Capitol Theatre in Port Alberni: Portal Players productions and visiting concerts and comedy.', 'tickets.html', body)

VOTY = [
    ('2006', 'Pam Aspinall'), ('2007', 'Bob Mayr'), ('2008', 'Doreen Anderson'), ('2009', 'Mary Ann Naesgaard'),
    ('2010', 'Peter Wienold'), ('2011', 'Denis Levasseur'), ('2012', 'Hannele Talkio'), ('2013', 'Sandy Bouleau'),
    ('2014', 'Elliot Drew'), ('2015', 'Janet Deakin'), ('2016', 'Carrera Schroeder'), ('2017', 'Diena Tyne'),
    ('2018', 'Melissa Lowe'), ('2019', 'Heather Maloney<br>Marina Connah'), ('2020', 'Brent Ronning'), ('2021', 'Mitch Coté'),
    ('2022', 'Naomi Boutwell'), ('2023', 'Nicole Foster'), ('2024', 'Teresa Drew'), ('2025', 'Cydney Pedersen<br>Darien Edgeler'), ('2026', 'Liane Fitzpatrick'),
]

def voty_box():
    """Doreen Anderson Volunteer of the Year recipients, in the dark Previous Musicals box style."""
    li = ''.join(f'<li><span class="ps-when">{y}</span><span class="ps-title">{n}</span></li>' for y, n in VOTY)
    return f'''<div class="ps-musicals ps-voty" id="volunteer-of-the-year">
        <img class="voty-logo" src="img/ppds-logo-sm.jpg" alt="Portal Players Dramatic Society logo" width="110" height="160">
        <h3>Doreen Anderson Volunteer of the Year Award</h3>
        <p class="ps-note">This award honours the members whose time and work keep Portal Players and The Capitol Theatre going. It was named in 2010 in memory of longtime member Doreen Anderson, herself the 2008 recipient.</p>
        <ul style="--r3:{-(-len(VOTY)//3)};--r2:{-(-len(VOTY)//2)}">{li}</ul>
      </div>'''

def build_portal_players():
    body = page_head('Who we are', 'Portal Players Dramatic Society', "The Alberni Valley's community theatre company, and the volunteer owner and operator of The Capitol Theatre.", [(None, 'Portal Players')])
    body += f'''
<section class="block">
  <div class="wrap layout">
    <div class="main prose">
      <h2>A volunteer company with its own theatre</h2>
      <p>Portal Players Dramatic Society is a volunteer, membership-driven theatre company in Port Alberni on Vancouver Island. Since 1978 we have been putting Alberni Valley talent on stage, and since 1989 we have owned and run The Capitol Theatre.</p>
      <p>Every actor, director, designer, technician and usher is a volunteer. A board of directors and executive committee, elected by our members, oversees the society and the theatre.</p>
      <h2>What we do</h2>
      <ul>
        <li>Produce an annual season of three or four plays and musicals</li>
        <li>Run improv nights, workshops, rehearsals and auditions</li>
        <li>Host membership and board meetings</li>
        <li>Open the theatre to touring acts, concerts and community events</li>
      </ul>
      <h2>Our vision</h2>
      <p>To build community appreciation for the performing arts, and to be known for progressive, innovative and dynamic entertainment and educational programs.</p>
      <h2>Our mission</h2>
      <p>Portal Players produces plays, runs a civic theatre, and offers educational programs, mentorship and outreach for youth and adults. We work with arts and business partners, advocate for diverse cultural experiences in the Alberni Valley, and operate The Capitol Theatre.</p>
      <p><strong>Ultimately, Portal Players believes in the power of art to bring all people together.</strong></p>
      <h2>Our partners</h2>
      <p>Portal Players Dramatic Society is a member of the Alberni Valley Chamber of Commerce, the Alberni Valley Community Arts Council and Theatre BC. We benefit from the Alberni Valley Community Foundation’s Community Fund Grants, as well as Community Gaming Grants from the Province of BC.</p>
      {voty_box()}
    </div>
    <aside class="stack">
      <img class="ppds-logo" src="img/ppds-logo.jpg" alt="Portal Players Dramatic Society logo" width="600" height="875">
      <div class="box"><h3>Join us</h3><p>Members can act, crew, vote at the AGM and run for the board.</p><a class="btn btn-solid" href="membership.html">Become a member</a></div>
      <div class="box"><h3>STAGES Youth Theatre</h3><p>Acting classes and shows for young people ages 5 and up.</p><a href="stages.html"><b>About STAGES →</b></a></div>
      <div class="box"><h3>Governance</h3><p>Board of directors, committees, constitution and bylaws.</p><a href="board.html"><b>Board &amp; governance →</b></a></div>
      <div class="box"><h3>Our history</h3><p>From a college gym in 1978 to our own 1936 theatre.</p><a href="history.html"><b>Read the story →</b></a></div>
      <div class="box"><h3>Past seasons</h3><p>The plays, musicals, pantos and one-acts we’ve staged since 1978.</p><a href="history.html#past-seasons"><b>See past seasons →</b></a></div>
      <div class="box"><h3>Helen Ford</h3><p>The generous bequest behind the renovation of our theatre and the Helen Ford Lobby.</p><a href="helen-ford.html"><b>Meet Helen Ford →</b></a></div>
    </aside>
  </div>
</section>'''
    page('portal-players.html', 'Portal Players Dramatic Society · Community Theatre in Port Alberni', "Portal Players Dramatic Society is the Alberni Valley's volunteer community theatre company, staging plays and musicals since 1978 and running The Capitol Theatre.", 'portal-players.html', body, jsonld=[SOCIETY_LD])

def build_membership():
    body = page_head('Portal Players', 'Membership', 'Members make every show happen. Join to act, crew, volunteer and have your say in how the society is run.', [('portal-players.html', 'Portal Players'), (None, 'Membership')])
    body += f'''
<section class="block">
  <div class="wrap">
    <div class="cards two" style="max-width:820px">
      <div class="box" style="text-align:center"><div class="eyebrow">Individual</div><p style="font-family:var(--marquee);font-weight:900;font-size:64px;color:var(--ink);line-height:1">$10</p><p>per year</p></div>
      <div class="box" style="text-align:center"><div class="eyebrow">Family</div><p style="font-family:var(--marquee);font-weight:900;font-size:64px;color:var(--ink);line-height:1">$20</p><p>per year</p></div>
    </div>
    <p style="margin:22px 0 0"><a class="btn btn-solid" href="{MEMBER_URL}">Join online</a></p>
    <p style="font-size:15px;color:var(--ink-2);margin-top:12px">All memberships expire September 30 each year.</p>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap layout">
    <div class="main prose">
      <h2>Why join</h2>
      <ul>
        <li><strong>Get on stage or backstage.</strong> Only PPDS members can take part in productions and activities: actors, production crew, technical operators and all volunteers, including front of house and box office.</li>
        <li><strong>Have your say.</strong> Members in good standing can vote at the Annual General Meeting.</li>
        <li><strong>Lead the society.</strong> Members can run for the board of directors or executive committee.</li>
        <li><strong>Hear it first.</strong> Auditions, workshops and calls for volunteers.</li>
      </ul>
      <div class="note">To vote at the AGM you must be a member in good standing. To run for the board, you must have been a member in good standing for 180 days before the meeting.</div>
      <h2>Life members</h2>
      <p>Portal Players honours these life members for their outstanding service to the society:</p>
      <ul style="columns:2;column-gap:32px"><li>Cindy Solda</li><li>Elliot Drew</li><li>Peter Wienold</li><li>Brent Ronning</li><li>Hannele Talkio</li><li>Diena Tyne</li><li>Teresa Drew</li></ul>
    </div>
    <aside class="stack">
      <div class="box"><h3>Ways to help</h3><p>From acting and directing to costumes, lights, props, box office, poster design and the board of directors: more than thirty ways to help.</p><a href="get-involved.html#volunteer"><b>Volunteer roles →</b></a></div>
      <div class="box"><h3>Members' Facebook group</h3><p>Our private group for Portal Players members: auditions, volunteer calls and backstage news.</p><a href="https://www.facebook.com/groups/10278245586"><b>Join the members' group →</b></a></div>
      <div class="box"><h3>Newsletter only?</h3><p>Email <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a> or sign up at the bottom of this page.</p></div>
    </aside>
  </div>
</section>'''
    page('membership.html', 'Membership · Portal Players, Port Alberni', 'Join Portal Players Dramatic Society in Port Alberni for $10 a year, or $20 for a family. Act, crew, volunteer and vote at the AGM of the Alberni Valley’s theatre company.', 'portal-players.html', body)

# Current call for volunteers (set CREW_CALL = '' when filled)
CREW_CALL = ''   # Christmas Crisis crew call filled (Dec 7, 2026); previous text is in git history

# Photos with Santa decorating call: shown on the home page under the hero until the decorating day has passed
SANTA_CALL = _dt.date.today() <= _dt.date(2026, 12, 6)
SANTA_NOTICE = ('''<section class="santa-call" aria-label="Volunteers needed for Photos with Santa">
  <div class="wrap"><div class="sc-card">
    <a class="sc-poster" href="img/santa-decorating-2026-750.jpg" target="_blank" title="Decorating for Photos with Santa (opens larger)"><img src="img/santa-decorating-2026-sm.jpg" alt="Poster: Decorating for our annual fundraiser, Pictures with Santa. Volunteers needed, December 6 at 11:00 am" width="500" height="500"></a>
    <div class="sc-text">
      <div class="eyebrow">Volunteers needed</div>
      <h2>Help us deck the halls for <em>Photos with Santa</em></h2>
      <p>Our annual <strong>Photos with Santa</strong> fundraiser is coming to The Capitol Theatre, and Santa&rsquo;s workshop won&rsquo;t decorate itself. Join our team of elves on <strong>Sunday, December 6 at 11:00 am</strong> to string the lights, trim the tree and get the stage ready for Santa&rsquo;s visit.</p>
      <p>Afternoon eats will be provided, and the fun is built in!</p>
      <p class="sc-rsvp">Will you be there? RSVP to Liane at <a href="mailto:capitoltheatre@shaw.ca?subject=Photos%20with%20Santa%20decorating%20(December%206)">capitoltheatre@shaw.ca</a></p>
    </div>
  </div></div>
</section>''' if SANTA_CALL else '')

# Promo video block (muted, click to play) for an event with a 'video' key; shown until the run ends
# Christmas Crisis promo on the home page: a compact strip above the Pen Pals section while Pen Pals runs,
# then a full-size feature in its place from November 29 until the run ends (December 20)
def ccc_promo():
    ev = next((e for e in EVENTS if e['slug'] == 'christmas-crisis'), None)
    if not ev or TODAY > ev['end_d']: return ''
    tix = f'<a class="btn btn-amber" href="{ev["tix"]}">Get tickets</a>' if ev.get('tix') else ''
    more = f'<a class="btn btn-line-light" href="show-{ev["slug"]}.html">Show details</a>'
    if TODAY <= _dt.date(2026, 11, 28):
        return f'''<section class="ccc-mini" aria-label="Christmas Crisis at the Capitol">
  <div class="wrap ccm-grid">
    <a class="ccm-img" href="show-{ev['slug']}.html"><img src="{ev['img']}" alt="{E(ev['alt'])}" width="1192" height="671" loading="lazy"></a>
    <div class="ccm-text">
      <div class="eyebrow">Coming in December · A family show</div>
      <h2><em>Christmas Crisis at the Capitol</em></h2>
      <p><strong>December 11–13 &amp; 18–20 · 7:00 pm.</strong> Carolling, a lost reindeer and a melting snowman: Port Alberni has to sing to save Christmas! Adults $20, children $10.</p>
    </div>
    <div class="ccm-btns">{tix}{more}</div>
  </div>
</section>'''
    return f'''<section class="ccc-full" aria-label="Christmas Crisis at the Capitol">
  <div class="wrap"><div class="ccf-video"><div class="eyebrow">Watch</div><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/NEW0hRT1OXc?rel=0&amp;playsinline=1&amp;modestbranding=1" title="Christmas Crisis at the Capitol video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div><div class="ccf-video"><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/WGq32LUJ4sM?rel=0&amp;playsinline=1&amp;modestbranding=1" title="Christmas Crisis at the Capitol video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div></div>
  <div class="wrap ccf-grid">
    <a class="ccf-img" href="{ev.get('poster_link', ev['img'])}" target="_blank" title="Open the poster larger"><img src="{ev['img']}" alt="{E(ev['alt'])}" width="1192" height="671"></a>
    <div class="ccf-text">
      <div class="eyebrow">Portal Players presents · A family show</div>
      <h2><em>Christmas Crisis at the Capitol</em></h2>
      <p class="ccf-hook">Santa&rsquo;s Toy Shop runs on Port Alberni cheer, and the Cheer Meter just hit zero.</p>
      <p>W-XMAS is broadcasting live from the Capitol, the backup power grid for Santa&rsquo;s Toy Shop. Add a lost reindeer, a flattened Grandma and a melting snowman, and only one thing can save Christmas: <strong>you</strong>. Bring the kids, bring your voice, and bring your best reindeer nose!</p>
      <p class="ccf-when"><strong>December 11, 12, 13, 18, 19 &amp; 20</strong><br>7:00 pm · box office opens 6:00 pm<br>Adults (13+) $20 · Children (over 2) $10</p>
      <p class="ccf-by">Written and directed by Liane Fitzpatrick · Carolling, great for all ages</p>
      <div class="pv-btns">{tix}{more}</div>
    </div>
  </div>
</section>'''

def video_block(ev, on_show_page=False):
    if not ev.get('video') or ev['end_d'] < TODAY: return ''
    btns = (f'<a class="btn btn-amber" href="{ev["tix"]}">Buy tickets</a>' if ev.get('tix') else '') + \
           ('' if on_show_page else f'<a class="btn btn-line-light" href="show-{ev["slug"]}.html">Show details</a>')
    team = ''
    if ev.get('donation_photo'):
        dp, dcap = ev['donation_photo']
        team = f'<div class="wrap"><figure class="pv-team"><a href="{dp}-1000.jpg" target="_blank" title="Open the photo larger"><img src="{dp}.jpg" alt="{E(_plain(dcap))}" width="800" height="494" loading="lazy"></a><figcaption><span class="pv-cap-head">$1,350 for Alberni Valley Breast Connections</span>{dcap}</figcaption></figure></div>'
    if ev.get('team_photo'):
        tp, tcap = ev['team_photo']
        team += f'<div class="wrap"><figure class="pv-team pv-rev"><a href="{tp}-1000.jpg" target="_blank" title="Open the photo larger"><img src="{tp}.jpg" alt="{E(_plain(tcap))}" width="800" height="611" loading="lazy"></a><figcaption>{tcap}</figcaption></figure></div>'
    more = ''
    if ev.get('video2'):
        v2, v2t, v2e = ev['video2']
        more = (f'<div class="wrap"><div class="pv-more"><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/{v2}?rel=0&amp;playsinline=1&amp;modestbranding=1" title="{E(_plain(v2t))}" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
                f'<div class="pv-text"><div class="eyebrow">{v2e}</div><h2>{v2t}</h2>' + (f'<div class="pv-btns"><a class="btn btn-amber" href="{ev["tix"]}">Buy tickets</a></div>' if ev.get('tix') else '') + '</div></div></div>')
    fund = ''
    if PP_FUND and ev['slug'] == 'pen-pals':
        fund = '<div class="wrap">' + PP_FUND_BLOCK.replace('{btn}', f'<p><a class="btn btn-amber" href="{ev["tix"]}">Buy opening-night tickets</a></p>' if ev.get('tix') else '') + '</div>'
    return f'''<section class="promo-video" aria-label="{E(_plain(ev['title']))} video">
  <div class="wrap pv-grid">
    <div class="pv-text">
      <div class="eyebrow">Watch the video</div>
      <h2>Learn more about our current production, <em>{ev['title']}</em></h2>
      <p>{_plain(ev['long'])} at The Capitol Theatre.</p>
      <div class="pv-btns">{btns}</div>
    </div>
    <div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/{ev['video']}?rel=0&amp;playsinline=1&amp;modestbranding=1" title="{E(_plain(ev['title']))} video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
  </div>
  {team}
  {more}
  {fund}
</section>'''

# Twinkling Christmas-light garland around the Photos with Santa story
SF_LIGHTS = ('<div class="sf-lights" aria-hidden="true">' + ''.join(
    f'<div class="sf-strip sf-{side}">' + '<i></i>' * n + '</div>' for side, n in (('top', 22), ('bottom', 22), ('left', 8), ('right', 8))) + '</div>')

# Photos with Santa feature story: home page, under the decorating call, until the last Santa day
# Holiday push for the fundraising notebooks: home page (ended early, December 20)
NOTEBOOK_GIFT = ('''<section class="nb-gift" aria-label="Capitol Theatre notebooks: a stocking stuffer">
  <div class="wrap"><div class="nbg-card">
    <a class="nbg-cover" href="https://geni.us/CapitolTheatreState1" title="Order the small notebook"><img src="img/notebook-cover.jpg" alt="The Capitol Theatre Lined Notebook cover, showing the theatre on opening day in 1936" width="1224" height="1584" loading="lazy"></a>
    <div class="nbg-text">
      <div class="eyebrow">Stocking stuffer · Fundraiser</div>
      <h2>Stuff a stocking, support the stage</h2>
      <p>Looking for a little something for the theatre lover, writer, list-maker or doodler on your list? Our <strong>Capitol Theatre lined notebooks</strong> carry the 1936 opening-day photo of the theatre on the cover, with 120 lined pages inside, waiting for scripts, lists and big ideas.</p>
      <p class="nbg-why"><strong>$10 from every copy goes straight to Portal Players</strong>, helping keep the lights on at our historic theatre.</p>
      <div class="nbg-sizes">
        <a class="btn btn-solid" href="https://geni.us/CapitolTheatreState1">Small, 5.5 × 8.5<span>Stocking-sized</span></a>
        <a class="btn btn-line" href="https://geni.us/CapitolTheatreLetter1">Large, 8.5 × 11<span>Desk-sized</span></a>
      </div>
      <p class="nbg-note">Order online through Amazon. Order early to make sure it arrives in time for Christmas.</p>
    </div>
  </div></div>
</section>''' if _dt.date.today() <= _dt.date(2026, 12, 20) else '')

SANTA_FEATURE = ('''<section class="santa-feature" aria-label="Photos with Santa">
  <div class="wrap"><div class="sf-video"><div class="eyebrow">Watch</div><div class="pv-frame"><iframe src="https://www.youtube-nocookie.com/embed/rvhcwTzpJag?rel=0&amp;playsinline=1&amp;modestbranding=1" title="Photos with Santa at the Capitol video" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div></div>
  <div class="wrap"><div class="sf-card">
    ''' + SF_LIGHTS + '''
    <div class="sf-text">
      <div class="eyebrow">Annual fundraiser · By donation</div>
      <h2>Photos with Santa at The Capitol Theatre</h2>
      <p>Santa is trading the North Pole for Argyle Street. For two weekends in December he&rsquo;ll be settled into his favourite armchair on the Capitol&rsquo;s stage, surrounded by the tree, the twinkle lights and a pile of presents, ready to hear what&rsquo;s on everyone&rsquo;s list.</p>
      <p class="sf-when"><strong>Saturdays &amp; Sundays, December 12, 13, 19 &amp; 20</strong><br>11:00 am to 3:00 pm</p>
      <p>There are no tickets and no appointments: just drop in. Photos with Santa is an annual fundraiser, so admission is <strong>by donation: pay what you can</strong>. Santa supplies the smiles; <strong>you bring the camera!</strong></p>
      <p><a class="btn btn-solid" href="show-photos-with-santa.html">Photos with Santa details</a></p>
    </div>
    <a class="sf-photo" href="img/santa-photos-2026-650.jpg" target="_blank" title="Open the full Photos with Santa poster"><img src="img/santa-photos-2026-crop.jpg" alt="Santa in a gold armchair beside a Christmas tree, with a smiling child on his knee" width="864" height="618" loading="lazy"></a>
  </div></div>
</section>''' if _dt.date.today() <= _dt.date(2026, 12, 20) else '')

CREW_NOTICE = ('''<section class="crew-notice" aria-label="Volunteers needed">
  <div class="wrap"><a href="get-involved.html#crew-call"><img class="cn-img" src="img/christmas-crisis-share-b.jpg" alt="Christmas Crisis at the Capitol" width="240" height="126"><span class="cn-body"><span class="cn-tag">Urgent · volunteers needed</span><span class="cn-head"><em>Christmas Crisis at the Capitol</em> needs a props person and backstage help</span><span class="cn-text">Can you lend a hand with props or work backstage for our family Christmas show, December 11–20? Please contact Liane at fitz@shaw.ca.</span><span class="cn-more">See the details →</span></span></a></div>
</section>''' if CREW_CALL else '')

AUDITION_CALL = ('''<div class="crew-call aud" id="auditions">
  <a class="crew-poster" href="show-lips-together-teeth-apart.html" title="About the show"><img src="img/lips-auditions.jpg" alt="Lips Together, Teeth Apart artwork: two stacked teacups" loading="lazy"></a>
  <div class="crew-text">
    <div class="eyebrow">Auditions</div>
    <h3><em>Lips Together, Teeth Apart</em></h3>
    <p>By Terrence McNally · directed by Diena Tyne · on stage April 15 – May 1, 2027.</p>
    <dl><dt>Dates</dt><dd>December 7, 8 and 10, 2026</dd><dt>Time</dt><dd>7 to 9 pm</dd></dl>
    <p><strong>To book your audition date and time,</strong> email ''' + AUD_MAIL + '''. Information on what to prepare will be sent to you by email.</p>
  </div>
</div>''' if AUDITIONS else '')


AUDITION_NOTICE = ('''<section class="crew-notice aud" aria-label="Auditions">
  <div class="wrap"><a href="get-involved.html#auditions"><img class="cn-img" src="img/lips-auditions-banner.jpg" alt="Lips Together, Teeth Apart: two stacked teacups" width="240" height="150"><span class="cn-body"><span class="cn-tag">Auditions</span><span class="cn-head">Audition for <em>Lips Together, Teeth Apart</em></span><span class="cn-text">December 7, 8 and 10, 7 to 9 pm. Email dienatyne@gmail.com to book your audition date and time; details on what to prepare will be sent by email.</span><span class="cn-more">See the audition details →</span></span></a></div>
</section>''' if AUDITIONS else '')

def build_get_involved():
    roles = ['Acting', 'Directing', 'Assistant directing', 'Show production', 'Costumes', 'Sewing', 'Wardrobe maintenance', 'Sound', 'Lights', 'Set design', 'Set construction', 'Props', 'Make-up', 'Cast party', 'Concession &amp; refreshments', 'Front of house &amp; ushering', 'Theatre maintenance', 'Clean up', 'Publicity', 'Photography', 'Poster design &amp; distribution', 'Box office sales', 'Corporate sponsorships', 'Play writing', 'Play reading', 'Orchestra', 'Chorus', 'Board of directors', 'Zone festival']
    role_li = ''.join(f'<li>{r}</li>' for r in roles)
    body = page_head('Every seat, light and curtain is volunteer-powered', 'Get Involved', 'Four ways to keep the lights on at the Capitol.', [(None, 'Get Involved')])
    body += f'''
<section class="block">
  <div class="wrap">
    <div class="cards four">
      <a class="box" href="membership.html" style="text-decoration:none;color:inherit"><div class="eyebrow">I</div><h3>Become a member</h3><p>From $10 a year.</p></a>
      <a class="box" href="#volunteer" style="text-decoration:none;color:inherit"><div class="eyebrow">II</div><h3>Volunteer</h3><p>On stage, backstage or front of house.</p></a>
      <a class="box" href="#sponsor" style="text-decoration:none;color:inherit"><div class="eyebrow">III</div><h3>Sponsor Our Season</h3><p>Put your business in the spotlight.</p></a>
      <a class="box" href="#donate" style="text-decoration:none;color:inherit"><div class="eyebrow">IV</div><h3>Donate</h3><p>Support a registered charity.</p></a>
    </div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap layout">
    <div class="main prose">
      <h2 id="volunteer">Volunteer</h2>
      {CREW_CALL}
      <p>No experience needed. Pick something you love or something you'd like to learn:</p>
      <ul class="roles">{role_li}</ul>
      <p>…and much more!</p>
      <p>Volunteers take part as members of Portal Players. <a href="membership.html">Join from $10 a year</a>, then email <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a> to tell us what interests you.</p>

      <h2 id="propose">Auditions &amp; show proposals</h2>
      {AUDITION_CALL}
      <p><strong>{'Future auditions' if AUDITIONS else 'Auditions'}:</strong> subscribe to our email newsletter to get notice of upcoming auditions.</p>
      <p><strong>Proposing a show:</strong> each season is planned about a year ahead. When the season is being developed, our Artistic Direction Committee (ADC) puts out a call for proposals. Subscribe to the email newsletter for updates.</p>

      <h2 id="sponsor">Sponsor Our Season</h2>
      <p>{SP}</p>
      <p><a class="btn btn-solid" href="sponsor.html">See partnership packages</a></p>

      <h2 id="donate">Donate</h2>
      <p>Portal Players Dramatic Society is a federally registered charitable organization and a provincially registered non-profit society. Your gift keeps a 90-year-old building alive and the stage lit for the next generation, and cash donations are tax deductible. Official donation receipts are issued for income tax purposes.</p>
      <p style="font-size:16px"><strong>Charitable registration number:</strong> 89081 5442 RR0001 · <strong>BC Society No.</strong> S-24357</p>
      <ul>
        <li><strong>e-Transfer</strong> to <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a></li>
        <li><strong>Visa or Mastercard</strong>: call 250-723-1195 or drop in at the box office</li>
      </ul>

      <div class="nb-row nb-withhead">
        <img src="img/notebook-cover.jpg" alt="The Capitol Theatre Lined Notebook cover" loading="lazy">
        <div>
          <h2 id="notebooks">Buy a notebook</h2>
          <p>Our Capitol Theatre lined notebooks feature the 1936 opening-day photo. $10 from every copy goes to Portal Players. Produced in partnership with PWA Publishing.</p>
          <p><a href="https://geni.us/CapitolTheatreLetter1"><b>Large, 8.5 × 11 →</b></a> &nbsp; <a href="https://geni.us/CapitolTheatreState1"><b>Small, 5.5 × 8.5 →</b></a></p>
        </div>
      </div>
      {voty_box()}
    </div>
    <aside class="stack">
      {VISIT_BOX}
      <div class="box gi-bald" id="gi-bald"><h3>Sponsorship pays off</h3><p style="font-size:15px">When our 2009 sponsorship drive passed its $20,000 goal, theatre manager Elliot Drew kept his promise and went bald.</p><figure class="ar-vid"><button type="button" class="ar-yt" data-yt="Zj_xehghKdc" data-start="" aria-label="Play video: Good Sponsorships = Bald Elliot!"><img src="https://i.ytimg.com/vi/Zj_xehghKdc/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><span class="ar-play" aria-hidden="true"></span></button><figcaption>Good Sponsorships = Bald Elliot! <span class="ar-src">· Portal Players video, 2010 · <a href="https://www.youtube.com/watch?v=Zj_xehghKdc" target="_blank" rel="noopener">YouTube</a></span></figcaption></figure></div>
      <div class="box"><h3>Pictures with Santa (2025)</h3><p style="font-size:15px">Each December, Santa visits The Capitol Theatre for family photos, a Portal Players fundraiser.</p><figure class="ar-vid"><button type="button" class="ar-yt" data-yt="cxMbuIvr3cE" data-start="" aria-label="Play video: Pictures with Santa at Port Alberni's Capitol Theatre"><img src="https://i.ytimg.com/vi/cxMbuIvr3cE/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><span class="ar-play" aria-hidden="true"></span></button><figcaption>Pictures with Santa at Port Alberni’s Capitol Theatre! <span class="ar-src">· Video courtesy of The Scoop On Port Alberni (Alberni Valley Media), 2025 · <a href="https://www.youtube.com/watch?v=cxMbuIvr3cE" target="_blank" rel="noopener">YouTube</a></span></figcaption></figure></div>
    </aside>
  </div>
</section>'''
    page('get-involved.html', 'Get Involved · Portal Players, Port Alberni', 'Volunteer on stage, backstage or front of house, become a member, sponsor our season or donate, and help keep live theatre thriving in Port Alberni.', 'get-involved.html', body, ARCHIVE_JS + GI_ALIGN_JS)

def build_rentals():
    body = page_head('Live at the Capitol', 'Rent the Theatre', 'Concerts, recitals, film nights, memorials, conferences and touring shows. Put your name on the marquee in downtown Port Alberni.', [(None, 'Rentals')])
    body += f'''
<section class="block">
  <div class="wrap layout">
    <div class="main prose">
      <p style="font-size:19px">Looking for a venue in Port Alberni? The Capitol Theatre is a 230-seat performing arts venue and event space in the heart of downtown, available to rent for concerts, recitals, dance and theatre, film screenings, conferences, fundraisers, celebrations of life and community events.</p>
      <h2>The space</h2>
      <div class="cards" style="margin-bottom:28px">
        <div class="box"><p style="font-family:var(--marquee);font-weight:900;font-size:48px;color:var(--red);line-height:1">230</p><p>seats</p></div>
        <div class="box"><p style="font-family:var(--marquee);font-weight:900;font-size:48px;color:var(--red);line-height:1">1936</p><p>historic movie palace</p></div>
        <div class="box"><p style="font-family:var(--marquee);font-weight:900;font-size:48px;color:var(--red);line-height:1">Ramp</p><p>access to the main lobby</p></div>
      </div>
      <ul>
        <li>Stage with lighting and sound</li>
        <li>The Helen Ford Lobby for front of house and receptions</li>
        <li>Dressing and makeup rooms behind the stage</li>
        <li>Downtown location at 4th Avenue and Argyle Street, with street parking nearby</li>
      </ul>
      <h2>Rates &amp; what's included</h2>
      <p>For rental rates, availability and technical details, email <a href="mailto:capitoltheatre@shaw.ca?subject=Rental%20enquiry">capitoltheatre@shaw.ca</a> or use the booking enquiry form below.</p>
      <div class="note">Every rental helps Portal Players keep this historic 1936 theatre open. Your show will be listed on our What's On page as "Live at the Capitol."</div>
      <h2 id="enquire">Booking enquiry</h2>
      <form class="form" action="{FORM_ACTION}" method="post"><input type="hidden" name="form" value="rental"><input type="hidden" name="t" value=""><div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_url" tabindex="-1" autocomplete="off"></label></div>
        <label>Your name<input name="name" autocomplete="name" required></label>
        <label>Organisation<input name="organisation" autocomplete="organization"></label>
        <label>Email<input type="email" name="email" autocomplete="email" required></label>
        <label>Phone<input type="tel" name="phone" autocomplete="tel"></label>
        <label>Type of event<select name="type"><option>Concert</option><option>Theatre or dance</option><option>Recital</option><option>Film screening</option><option>Memorial or celebration</option><option>Meeting or conference</option><option>Other</option></select></label>
        <label>Preferred date(s)<input name="dates"></label>
        <label class="full">Tell us about your event<textarea name="details"></textarea></label>
        <div class="full"><button class="btn btn-solid" type="submit" style="border:0;cursor:pointer">Send enquiry</button></div>
      </form>{FORM_JS}
    </div>
    <aside class="stack">
      <div class="box dark"><h3 style="color:#F3EEE4">Talk to us</h3><p>Call <a href="tel:2507231195">250-723-1195</a> or email <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a>.</p></div>
      <img src="img/opening-day-1936.jpg" alt="The Capitol Theatre building" width="1260" height="1562" loading="lazy" style="filter:sepia(.3)">
    </aside>
  </div>
</section>'''
    page('rentals.html', 'Venue Rental in Port Alberni · The Capitol Theatre', 'Rent The Capitol Theatre, a 230-seat historic venue and event space in downtown Port Alberni, for concerts, recitals, conferences, film nights and celebrations of life.', 'rentals.html', body)

HASH_JS = '''<script>
/* Linked to a section (#past-seasons etc.): keep it in place while images above finish loading. */
(function(){var h=location.hash; if(!h||h.length<2) return; var t=document.getElementById(decodeURIComponent(h.slice(1))); if(!t) return;
  var stop=false; ['wheel','touchstart','keydown','mousedown'].forEach(function(e){addEventListener(e,function(){stop=true},{passive:true,once:true});});
  var de=document.documentElement; de.style.scrollBehavior='auto';
  function go(){ if(!stop) t.scrollIntoView(); }
  [].forEach.call(document.images,function(i){ if(!i.complete) i.addEventListener('load',function(){setTimeout(go,0);}); });
  addEventListener('load',function(){go(); setTimeout(go,300);}); setTimeout(function(){stop=true; de.style.scrollBehavior='';},5000);
})();
</script>'''

BALANCE_JS = '''<script>
/* Past musicals posters: one row when they fit; otherwise split into evenly balanced rows. */
[].forEach.call(document.querySelectorAll('.ps-musicals .ps-posters'),function(box){
  var items=[].slice.call(box.children); if(!items.length) return;
  function layout(){
    box.style.maxWidth='';
    var avail=box.getBoundingClientRect().width, gap=parseFloat(getComputedStyle(box).columnGap)||10;
    var widths=items.map(function(a){return a.getBoundingClientRect().width;});
    var n=items.length, rows=1, per=n;
    function rowWidth(start,k){var w=0;for(var i=start;i<Math.min(n,start+k);i++)w+=widths[i];return w+gap*(Math.min(n,start+k)-start-1);}
    function fits(k){for(var s=0;s<n;s+=k){if(rowWidth(s,k)>avail+0.5)return false;}return true;}
    while(rows<n){ per=Math.ceil(n/rows); if(fits(per)) break; rows++; }
    per=Math.ceil(n/rows);
    if(rows>1){ var need=0; for(var s=0;s<n;s+=per) need=Math.max(need,rowWidth(s,per)); box.style.maxWidth=Math.ceil(need+1)+'px'; }
  }
  var imgs=box.querySelectorAll('img'), left=imgs.length;
  [].forEach.call(imgs,function(im){ if(im.complete){if(--left===0)layout();} else im.addEventListener('load',function(){if(--left===0)layout();}); });
  var lastW=window.innerWidth; layout();
  window.addEventListener('resize',function(){ if(window.innerWidth!==lastW){ lastW=window.innerWidth; layout(); } });
});
/* Past seasons: split the season boxes into columns of near-equal height (order kept),
   then share out the leftover space as extra gap so the columns end level. */
(function(){
  var g=document.querySelector('.ps-grid'); if(!g) return;
  var boxes=[].slice.call(g.querySelectorAll('.ps-season')); if(!boxes.length) return;
  var GAP=24, COLGAP=28, MINW=300, timer;
  function reset(){ g.classList.remove('ps-js'); [].forEach.call(g.querySelectorAll('.ps-sp-in'),function(e){e.remove();}); boxes.forEach(function(b){b.style.marginBottom='';g.appendChild(b);});
    [].forEach.call(g.querySelectorAll('.ps-col'),function(c){c.remove();}); }
  /* keep sponsor thank-yous away from seasons marked data-nosp (not directly before or after them) */
  function noSpNear(){
    function isSp(e){return e && e.classList.contains('ps-sp-in');}
    function isNo(e){return e && e.hasAttribute('data-nosp');}
    [].forEach.call(g.querySelectorAll('.ps-sp-in'),function(sp){
      if(!isNo(sp.previousElementSibling) && !isNo(sp.nextElementSibling)) return;
      var par=sp.parentNode, was=[].indexOf.call(par.children,sp); par.removeChild(sp);
      var kids=[].slice.call(par.children), best=-1, bd=1e9;
      for(var at=0;at<=kids.length;at++){ var a=kids[at-1], b=kids[at];
        if(!a || !b || isSp(a) || isSp(b) || isNo(a) || isNo(b)) continue;   /* only between two ordinary seasons */
        var d=Math.abs(at-was); if(d<bd){bd=d;best=at;} }
      if(best>=0) par.insertBefore(sp, kids[best]||null);   /* no safe gap: leave it out */
    }); }
  function layout(){
    reset();
    var w=g.clientWidth, n=Math.max(1,Math.min(3,Math.floor((w+COLGAP)/(MINW+COLGAP))));
    if(n<2){ /* one column (phones): spread the sponsor thank-yous evenly down the list */
      var pl=document.querySelector('.ps-sp-pool'); if(!pl) return;
      var one=[].slice.call(pl.children).map(function(e){var c=e.cloneNode(true);c.classList.add('ps-sp-in');c.style.marginBottom='24px';return c;});
      for(var q=one.length-1;q>0;q--){var r1=Math.floor(Math.random()*(q+1)),t1=one[q];one[q]=one[r1];one[r1]=t1;}
      one.forEach(function(sp,j){ var at=Math.round((j+1)*boxes.length/(one.length+1)); g.insertBefore(sp, boxes[Math.min(at,boxes.length-1)]); });
      noSpNear(); return; }
    g.classList.add('ps-js');
    var cols=[]; for(var i=0;i<n;i++){var c=document.createElement('div');c.className='ps-col';g.appendChild(c);cols.push(c);}
    boxes.forEach(function(b){cols[0].appendChild(b);});            /* measure at column width */
    var h=boxes.map(function(b){return b.getBoundingClientRect().height;});
    var m=h.length, pre=[0]; for(var i=0;i<m;i++) pre.push(pre[i]+h[i]);
    function span(a,b){return pre[b]-pre[a]+GAP*(b-a-1);}           /* boxes a..b-1 */
    /* best contiguous split into n columns, minimising the tallest */
    var best=[], cut=[]; for(var k=0;k<=n;k++){best.push([]);cut.push([]);}
    for(var j=0;j<=m;j++){best[1][j]=j?span(0,j):0;cut[1][j]=0;}
    for(var k=2;k<=n;k++) for(var j=0;j<=m;j++){ best[k][j]=Infinity;
      for(var i=k-1;i<=j;i++){ var v=Math.max(best[k-1][i], i<j?span(i,j):0); if(v<best[k][j]){best[k][j]=v;cut[k][j]=i;} } }
    var ends=[m]; for(var k=n;k>1;k--) ends.unshift(cut[k][ends[0]]); ends.unshift(0);
    for(var k=0;k<n;k++) for(var i=ends[k];i<ends[k+1];i++) cols[k].appendChild(boxes[i]);
    /* sponsor thank-yous: every column gets some, spread evenly between its boxes; columns with spare room
       get more (sponsors repeat as needed), so the leftover space between boxes stays small */
    var pool=document.querySelector('.ps-sp-pool'), src=pool?[].slice.call(pool.children):[];
    if(src.length){
      var order=src.slice(); for(var i=order.length-1;i>0;i--){var r=Math.floor(Math.random()*(i+1)),t=order[i];order[i]=order[r];order[r]=t;}
      var ptr=0, give=cols.map(function(){return [];}), MAXEACH=1, used=order.map(function(){return 0;});
      function next(ci){ /* next sponsor not yet in this column, each shown at most MAXEACH times per page view */
        for(var pass=0;pass<2;pass++) for(var tries=0;tries<order.length;tries++){ var q=ptr%order.length, cand=order[q]; ptr++;
          if(used[q]>=MAXEACH) continue; if(pass===0 && give[ci].indexOf(cand)>=0) continue; used[q]++; return cand; }
        return null; }
      var probe=src[0].cloneNode(true); probe.classList.add('ps-sp-in'); cols[0].appendChild(probe);
      var spH=probe.getBoundingClientRect().height+GAP; probe.remove();
      var hs=cols.map(function(c){return c.getBoundingClientRect().height;});
      cols.forEach(function(c,ci){ var sp=next(ci); if(sp){ give[ci].push(sp); hs[ci]+=spH; } });   /* one each to start */
      var target=Math.max.apply(null,hs), guard=0;
      while(guard++<60){ var k=-1, room=0;
        for(var c=0;c<n;c++){ var rm=target-hs[c]; if(rm>room){room=rm;k=c;} }
        if(k<0 || room<spH*0.85) break;
        if(give[k].length>=cols[k].children.length+1){ hs[k]=target; continue; }   /* at most one per gap */
        var spn=next(k); if(!spn) break; give[k].push(spn); hs[k]+=spH; }
      cols.forEach(function(c,ci){ var kids=[].slice.call(c.children), m=kids.length, list=give[ci];
        list.forEach(function(sp,j){ var el=sp.cloneNode(true); el.classList.add('ps-sp-in');
          var at=Math.min(m,Math.floor((j+0.5)*(m+1)/list.length)); c.insertBefore(el, at>=m?null:kids[at]); }); });
    }
    noSpNear();
    [].forEach.call(g.querySelectorAll('.ps-sp-in'),function(e){e.style.marginBottom='';});
    var tall=Math.max.apply(null,cols.map(function(c){return c.getBoundingClientRect().height;}));
    cols.forEach(function(c){ var kids=c.children, extra=tall-c.getBoundingClientRect().height;
      if(kids.length>1 && extra>1){ var each=extra/(kids.length-1);
        for(var i=0;i<kids.length-1;i++) kids[i].style.marginBottom=(GAP+each)+'px'; } });
  }
  function soon(){ clearTimeout(timer); timer=setTimeout(layout,150); }
  /* Re-balance only when the page WIDTH changes. Phones and iPads fire resize events
     while scrolling (the address bar grows and shrinks); re-laying out then made the page jump. */
  var lastW=window.innerWidth;
  layout(); window.addEventListener('load',layout);
  window.addEventListener('resize',function(){ if(window.innerWidth!==lastW){ lastW=window.innerWidth; soon(); } });
})();
/* Past seasons by decade: in each decade, three columns of near-equal height (date order kept, reading down
   each column). Leftover height is shared between the productions inside each season and between the boxes,
   so every column ends level. Where that extra space would exceed T px per gap, a sponsor thank-you is added
   to the loosest column and the whole decade is re-balanced. Phones: one column, thank-yous spread down the list. */
(function(){
  var grids=[].slice.call(document.querySelectorAll('.dec-grid')); if(!grids.length) return;
  var GAP=24, COLGAP=28, MINW=300, T=36, timer;
  var pool=[].slice.call((document.querySelector('.ps-sp-pool')||{children:[]}).children);
  function shuffled(){ var o=pool.slice(); for(var i=o.length-1;i>0;i--){var r=Math.floor(Math.random()*(i+1)),t=o[i];o[i]=o[r];o[r]=t;} return o; }
  function isSp(e){ return e && e.classList.contains('ps-sp'); }
  function isNo(e){ return e && e.hasAttribute && e.hasAttribute('data-nosp'); }
  function lis(el){ return [].slice.call(el.querySelectorAll(':scope > ul > li')); }
  function gapsIn(el){ if(isSp(el)) return 0; var L=lis(el), n=0; for(var i=1;i<L.length;i++) if(!L[i-1].classList.contains('ps-bannerli')) n++; return n; }
  function reset(g){
    g.classList.remove('dj');
    g._seasons.forEach(function(el){ el.style.marginBottom=''; lis(el).forEach(function(li){li.style.paddingTop='';li.style.paddingBottom='';}); g.appendChild(el); });
    [].forEach.call(g.querySelectorAll('.dcol, .ps-sp'),function(c){c.remove();}); }
  function split(h,n){ var m=h.length, pre=[0]; for(var i=0;i<m;i++) pre.push(pre[i]+h[i]);
    function span(a,b){return pre[b]-pre[a]+GAP*(b-a-1);}
    var best=[],cut=[]; for(var k=0;k<=n;k++){best.push([]);cut.push([]);}
    for(var j=0;j<=m;j++){best[1][j]=j?span(0,j):0;cut[1][j]=0;}
    for(var k=2;k<=n;k++) for(var j=0;j<=m;j++){best[k][j]=Infinity;
      for(var i=k-1;i<=j;i++){var v=Math.max(best[k-1][i], i<j?span(i,j):0); if(v<best[k][j]){best[k][j]=v;cut[k][j]=i;}}}
    var ends=[m]; for(var k=n;k>1;k--) ends.unshift(cut[k][ends[0]]); ends.unshift(0); return ends; }
  function columns(g,n){
    g.classList.add('dj');
    var cols=[]; for(var i=0;i<n;i++){var c=document.createElement('div');c.className='dcol';g.appendChild(c);cols.push(c);}
    var spH=0; if(pool.length){ var pr=pool[0].cloneNode(true); cols[0].appendChild(pr); spH=pr.getBoundingClientRect().height; pr.remove(); }
    var order=shuffled(), used=0, seq=g._seasons.slice();
    seq.forEach(function(el){cols[0].appendChild(el);});
    var h=seq.map(function(el){return el.getBoundingClientRect().height;}), ends;
    for(var round=0;round<12;round++){
      ends=split(h,n);
      var colH=[],gaps=[]; for(var k=0;k<n;k++){ var s=0,gp=0,cnt=ends[k+1]-ends[k];
        for(var i=ends[k];i<ends[k+1];i++){ s+=h[i]; gp+=gapsIn(seq[i]); }
        for(var i=ends[k];i<ends[k+1];i++) if(isSp(seq[i])) gp+=2;
        s+=GAP*Math.max(0,cnt-1); if(!gp) gp=Math.max(0,cnt-1); colH.push(s); gaps.push(gp); }   /* slack goes between productions and around sponsor boxes */   /* slack goes between productions; box gaps stay even */
      var top=Math.max.apply(null,colH), worst=0, wc=-1;
      for(var k=0;k<n;k++){ var e=gaps[k]?(top-colH[k])/gaps[k]:(top-colH[k]); if(e>worst){worst=e;wc=k;} }
      if(worst<=T || used>=order.length || !spH) break;
      var a=ends[wc], b=ends[wc+1], mid=(a+b)/2, at=-1, bd=1e9;
      for(var x=a;x<=b;x++){ var L=seq[x-1], R=seq[x];
        if(isSp(L)||isNo(L)||isSp(R)||isNo(R)||(!L&&!R)) continue;
        var dd=Math.abs(x-mid); if(dd<bd){bd=dd;at=x;} }
      if(at<0) break;
      seq.splice(at,0,order[used++].cloneNode(true)); h.splice(at,0,spH);
    }
    cols.forEach(function(c){c.innerHTML='';});
    for(var k=0;k<n;k++) for(var i=ends[k];i<ends[k+1];i++) cols[k].appendChild(seq[i]);
    /* level the columns: share each column's leftover between its production gaps and its box gaps */
    var hs=cols.map(function(c){return c.getBoundingClientRect().height;}), top2=Math.max.apply(null,hs);
    cols.forEach(function(c,k){ var kids=[].slice.call(c.children), pairs=[];
      kids.forEach(function(el){ if(isSp(el)) return; var L=lis(el); for(var i=1;i<L.length;i++){ if(L[i-1].classList.contains('ps-bannerli')) continue; /* a feature photo stays tight to its show */ pairs.push([L[i-1],L[i]]); } });
      var left=top2-hs[k], sps=kids.filter(isSp), GT=parseFloat(getComputedStyle(g).marginTop)||0;
      var endSp=kids.length>1&&isSp(kids[kids.length-1]); var n=pairs.length+2*sps.length-(endSp?1:0); /* a sponsor at the foot of a column ends level with the boxes beside it */
      if(left<=0 && !sps.length) return;
      if(!n){ if(kids.length>1){ var e2=left/(kids.length-1); kids.slice(0,-1).forEach(function(el){ el.style.marginBottom=(GAP+e2)+'px'; }); } return; }
      var e=Math.max(0,left)/n;
      pairs.forEach(function(p){ p[0].style.paddingBottom=(parseFloat(getComputedStyle(p[0]).paddingBottom)+e/2)+'px';
        p[1].style.paddingTop=(parseFloat(getComputedStyle(p[1]).paddingTop)+e/2)+'px'; });
      /* a sponsor box sits centred in its space: the gap above it equals the gap below it
         (banner to sponsor = sponsor to season at the top; season to sponsor = sponsor to season in between) */
      var G=GAP+e;
      kids.forEach(function(el,i){ if(!isSp(el)) return;
        if(i===0) el.style.marginTop=Math.max(0,G-GT)+'px'; else kids[i-1].style.marginBottom=G+'px';
        el.style.marginBottom=(i===kids.length-1? GAP : G)+'px'; });
      if(sps.length){ var tops=cols.map(function(c){return c.getBoundingClientRect().height;}); }
    });
    /* a top sponsor gains GAP-GT on its own; take that back from the column's production gaps so the bottoms stay level */
    var hs2=cols.map(function(c){return c.getBoundingClientRect().height;}), top3=Math.max.apply(null,hs2);
    cols.forEach(function(c,k){ var d=top3-hs2[k]; if(Math.abs(d)<1) return; var kids=[].slice.call(c.children), L=[];
      kids.forEach(function(el){ if(isSp(el)) return; var x=lis(el); for(var i=1;i<x.length;i++) if(!x[i-1].classList.contains('ps-bannerli')) L.push(x[i]); });
      if(L.length){ var f=d/L.length; L.forEach(function(li){ li.style.paddingTop=(parseFloat(getComputedStyle(li).paddingTop)+f)+'px'; }); }
      else if(kids.length){ var last=kids[kids.length-1]; last.style.marginBottom=((parseFloat(last.style.marginBottom)||0)+d)+'px'; } });
  }
  function phone(){ /* one column: spread the thank-yous evenly down the whole list, never beside a no-sponsor season */
    var all=[]; grids.forEach(function(g){ all=all.concat(g._seasons); }); var order=shuffled();
    order.forEach(function(sp,j){ var at=Math.round((j+1)*all.length/(order.length+1));
      for(var t=0;t<all.length;t++){ var x=Math.min(all.length-1,at+t), B=all[x], A=all[x-1];
        if(B && !isNo(B) && !isNo(A) && !isSp(B.previousElementSibling)){ var el=sp.cloneNode(true); el.style.marginBottom='24px'; B.parentNode.insertBefore(el,B); break; } } }); }
  function layout(){
    grids.forEach(function(g){ if(!g._seasons) g._seasons=[].slice.call(g.querySelectorAll('.ps-season')); reset(g); });
    var w=grids[0].clientWidth, n=Math.max(1,Math.min(3,Math.floor((w+COLGAP)/(MINW+COLGAP))));
    if(n<2){ phone(); return; }
    grids.forEach(function(g){ columns(g,n); }); }
  function soon(){ clearTimeout(timer); timer=setTimeout(layout,150); }
  var lastW=window.innerWidth;
  layout(); window.addEventListener('load',layout);
  window.addEventListener('resize',function(){ if(window.innerWidth!==lastW){ lastW=window.innerWidth; soon(); } });
})();
</script>'''

STAGES_CLASSES = [
    ('Ages 5–11', 'Introductory', 'A great way to learn the basics and get comfortable performing on stage.',
     'Two class times, so you can choose the day that works best: <strong>Tuesdays 4–4:55 pm</strong> or <strong>Thursdays 4–4:55 pm</strong>.',
     ('$645', '$258', '$387', '$64.50')),
    ('Ages 10–15', 'Intermediate', 'A step up from Introductory. Students take on more responsibility, with some behind-the-scenes work as well as performing on stage. Students audition with a one-minute monologue to join this class.',
     '<strong>Thursdays 5–6 pm</strong>',
     ('$670', '$268', '$402', '$67')),
    ('Ages 14+', 'Company', 'A step up from Intermediate. Company performs a production with a full run in the spring, takes on a production role as well as an acting role in that show, and works backstage for all other STAGES shows.',
     '<strong>Tuesdays 5–7 pm</strong> and <strong>Wednesdays 4–6 pm</strong>',
     ('$770', '$308', '$462', '$77')),
]
STAGES_SHOWS = [
    ('Dec', '5', 'December Showcase', 'Saturday, December 5, 2026 · 7:30 PM',
     'Adults $15 · Students $10 · Children under 12 $5 · Family of 4 $30 · Family of 6 $45'),
    ('May', '14', '<em>Jane Eyre</em>', 'The Company production · May 14, 15, 21 &amp; 22, 2027 at 7:30 PM · May 16 &amp; 23 at 2 PM',
     'Adults $25 · Students $20 · STAGES students free'),
    ('Jun', '12', 'Year-End Show', 'Saturday, June 12, 2027 at 7:30 PM · Sunday, June 13 at 2 PM',
     'Adults $20 · Students $10 · Children under 12 $5 · Family of 4 $30 · Family of 6 $45'),
]
STAGES_EMAIL = 'stagesyouththeatrecompany@gmail.com'

def build_stages():
    cards = ''.join(f"""<div class="box st-class"><div class="eyebrow">{age}</div><h3>{name}</h3><p>{desc}</p>
        <p class="st-when">{when}</p>
        <ul class="st-fees"><li><b>{y}</b> full year <span>September–June</span></li><li><b>{s1}</b> + <b>{s2}</b> by semester <span>Sept–Dec, then Jan–June</span></li><li><b>{m}</b> per month</li></ul></div>"""
        for age, name, desc, when, (y, s1, s2, m) in STAGES_CLASSES)
    shows = ''.join(f"""<li class="st-show"><div class="d"><small>{mon}</small>{day}</div><div><h3>{t}</h3><p>{when}</p><p class="st-tix">{tix}</p></div></li>"""
        for mon, day, t, when, tix in STAGES_SHOWS)
    body = page_head('Portal Players', 'STAGES Youth Theatre', 'Acting classes and productions for young people ages 5 and up, at The Capitol Theatre.', [('portal-players.html', 'Portal Players'), (None, 'STAGES Youth Theatre')])
    body += f"""
<section class="block">
  <div class="wrap">
    <div class="head st-head"><div><div class="eyebrow">September to June</div><h2>Classes</h2></div><img class="st-logo" src="img/stages-badge.png" alt="Stages Youth Theatre logo" width="400" height="400"></div>
    <p class="st-intro">STAGES is the youth theatre program of Portal Players Dramatic Society. All classes take place at The Capitol Theatre, with three levels from first-timers to a full spring production.</p>
    <div class="cards">{cards}</div>
    <div class="note st-reg"><strong>Registration</strong> for new students opens in <strong>September</strong> and again in <strong>January</strong>. It closes at the end of those months, when we cast our shows and begin rehearsals. To register, email <a href="mailto:{STAGES_EMAIL}?subject=STAGES%20registration">{STAGES_EMAIL}</a>.</div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap layout">
    <div class="main prose">
      <h2>STAGES shows, 2026–27</h2>
      <p>All shows are at The Capitol Theatre.</p>
      <ul class="st-shows">{shows}</ul>
      <h2>Meet the director</h2>
      <figure class="st-dir"><img src="img/gabby-eyford.jpg" alt="Gabby Eyford, Director of STAGES Youth Theatre" width="600" height="750" loading="lazy"><figcaption>Gabby Eyford</figcaption></figure>
      <p><strong>Gabby Eyford</strong> is the Director of the STAGES program. She took over as Director in 2024, but has been part of the program for many years. Gabby grew up as a STAGES student, from elementary school all the way through high school. She then studied at VanArts in Vancouver, graduating from the Acting for Film and Television program in 2020. Shortly after, she returned to Port Alberni and began assisting with STAGES.</p>
      <p>Gabby has been overjoyed to see the program flourish over the past few years. She loves creating a welcoming and safe space for students to express themselves.</p>
    </div>
    <aside class="stack">
      <div class="box dark st-mail"><h3 style="color:#F3EEE4">Contact STAGES</h3><p>Email <a href="mailto:{STAGES_EMAIL}">{STAGES_EMAIL}</a></p><p>Facebook: <a href="https://www.facebook.com/profile.php?id=100039501589467">Stages Youth Theatre</a><br>Instagram: <a href="https://www.instagram.com/stagesyouththeatre/">@stagesyouththeatre</a></p></div>
      <div class="box"><h3>Registration</h3><p>New students join in September and January. Registration closes at the end of each of those months.</p><a href="mailto:{STAGES_EMAIL}?subject=STAGES%20registration"><b>Email to register →</b></a></div>
      <div class="box"><h3>Past seasons</h3><p>Every Portal Players production we know of, from 1988 to today.</p><a href="history.html#past-seasons"><b>See the list →</b></a></div>
    </aside>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    {seasons.stages_callout()}
  </div>
</section>"""
    page('stages.html', 'STAGES Youth Theatre · Acting Classes in Port Alberni', 'After-school acting classes for ages 5 and up at The Capitol Theatre in Port Alberni, with showcases and a spring production. Register in September or January.', 'portal-players.html', body, BALANCE_JS)

GI_ALIGN_JS = """<script>
(function(){
  var box=document.getElementById('gi-bald'), h=document.getElementById('sponsor'); if(!box||!h) return;
  function place(){
    box.style.marginTop='';
    var side=box.parentNode.getBoundingClientRect(), main=h.closest('.main').getBoundingClientRect();
    if(side.top >= main.bottom - 4 || side.left < main.right - 4) return;   // stacked on small screens: leave in place
    var gap=h.getBoundingClientRect().top - box.getBoundingClientRect().top;
    if(gap>0) box.style.marginTop=(parseFloat(getComputedStyle(box).marginTop)||0)+gap+'px';
  }
  window.addEventListener('load',place); window.addEventListener('resize',place); place();
  // line the notebook cover up with the top of the "Buy a notebook" lettering
  function nb(){
    var h=document.getElementById('notebooks'), img=h&&h.closest('.nb-row').querySelector('img'); if(!img) return;
    var cs=getComputedStyle(h), c=document.createElement('canvas').getContext('2d');
    c.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
    var m=c.measureText('Buy'), lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.2;
    var fa=m.fontBoundingBoxAscent, fd=m.fontBoundingBoxDescent, cap=m.actualBoundingBoxAscent;
    if(!(fa&&cap)) return;
    var off=(lh-(fa+fd))/2+(fa-cap);
    img.style.marginTop=Math.max(0,Math.round(off))+'px';
  }
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(nb); window.addEventListener('load',nb); window.addEventListener('resize',nb); nb();
})();
</script>"""

ARCHIVE_JS = """<script>
(function(){
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.ar-yt'); if(!b) return;
    var f = document.createElement('iframe');
    var st = b.getAttribute('data-start');
    f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt') + '?autoplay=1&rel=0' + (st ? '&start=' + st : '');
    f.title = b.getAttribute('aria-label') || 'Video';
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    f._facade = b;
    b.parentNode.replaceChild(f, b);
  });
  // at most three panels open at once: opening a fourth closes the one opened longest ago
  // closing a panel stops any video playing inside it
  var openOrder = [];
  [].forEach.call(document.querySelectorAll('details.ar'), function(d){
    d.addEventListener('toggle', function(){
      var i = openOrder.indexOf(d);
      if (i > -1) openOrder.splice(i, 1);
      if (d.open) {
        openOrder.push(d);
        while (openOrder.length > 3) openOrder.shift().open = false;
        return;
      }
      [].forEach.call(d.querySelectorAll('.ar-vid iframe'), function(f){ if(f._facade) f.parentNode.replaceChild(f._facade, f); });
      [].forEach.call(d.querySelectorAll('video'), function(v){ v.pause(); });
    });
  });
})();
</script>"""

def build_history():
    body = page_head('Our story', '90 Years of Curtain Calls', 'From a silent-movie house to the Alberni Valley\'s home of the performing arts.', [('portal-players.html', 'Portal Players'), (None, 'Our history')])
    body += '''
<section class="block">
  <div class="wrap layout">
    <div class="main prose">
      <h2>The Port Theatre, 1914</h2>
      <p>Before the Capitol, there was the Port Theatre on First Avenue, across from Alberni Hardware. Jack Warren opened it in 1914. It seated 200, showed films every Wednesday and Saturday night, and an Edison cylinder gramophone supplied the music for the silent pictures.</p>
      <h2>The Capitol opens, 1936</h2>
      <p>Talking pictures arrived in 1929. In the hard years of the mid-1930s, Jack Warren saw the need for a larger, modern theatre and bought the corner of Fourth Avenue and Argyle Street in 1934. He died in December 1935 and never saw it open. His wife Louise and son Harold took over.</p>
      <p>The 450-seat Capitol Theatre opened with great fanfare on May 11, 1936, with Humphrey Bogart in <em>The Petrified Forest</em>. A 1937 newspaper called it a "community asset," with air conditioning, a modern sound system and a large chesterfield in the foyer. It ran as a cinema until the late 1970s.</p>
      <h3 class="hw-head">Harold E. Warren, Capitol Theatre owner for 50 years</h3>
      <p>Born in Port Alberni in 1914, Harold learned the movie business helping his father run the Port Theatre, and was just 21 when the Capitol opened. For the next 50 years it hosted thousands of movies and many local events. The Capitol was also the start of his business career, which went on to include the Paramount and Roxy theatres, the Beaver Valley Drive-In, the Village Theatre in Qualicum, CJAV radio and Alberni Cable Television. He sold his theatre business in 1986 and died in Port Alberni in 2005, at the age of 91.</p>
      <div class="hw-figs"><figure><img src="img/harold-warren-portrait.jpg" alt="Portrait of Harold E. Warren" width="559" height="640" loading="lazy"><figcaption>Harold E. Warren</figcaption></figure><figure><img src="img/harold-warren-at-his-desk.jpg" alt="Harold Warren at his desk, feet up" width="868" height="640" loading="lazy"><figcaption>At his desk</figcaption></figure><figure><img src="img/harold-warren-plaque.jpg" alt="Plaque honouring Harold E. Warren, Capitol Theatre owner for 50 years" width="577" height="640" loading="lazy"><figcaption>Commemorative plaque</figcaption></figure></div>
      <h2>Portal Players is born, 1978</h2>
      <p>In the fall of 1978, about twenty Port Alberni residents met in the North Island College gymnasium to talk about forming a drama group. Among them were Allan Markin, Gordon Scoffield, John Andrews, Margita Hartman, David Lord and Pam Aspinall. The college gym became their first stage, with risers built for effect and the staff room serving as the green room. Admission was free at first.</p>
      <p>Through the 1980s the company staged production after production, including <em>Funeral Tea</em>, <em>Street of Dreams</em>, <em>A Family Christmas</em> (1984), a sold-out <em>The Odd Couple</em> (1985), <em>Sing A Song of Sixpence</em> (1986) and <em>Cheating Cheaters</em> (1988). Portal Players competed in the North Island Zone Theatre BC festivals, winning praise for "thoroughly professional backstage skills" and individual awards.</p>
      <h2>Buying the Capitol, 1989</h2>
      <p>Looking for a bigger home, the members set their sights on the old Capitol. In 1989, against the better judgment of some, they bought it, and never looked back. The roof was repaired, dressing and makeup rooms were built, the washrooms rebuilt, and lighting and sound installed. It took more than $150,000 in grants and donations, eight months and countless volunteer hours. Project manager Maurice Farn called it "the impossible dream."</p>
      <p>The new home opened on September 27, 1989, with <em>Something's Afoot</em>, followed that Christmas by <em>The Red Shoes</em>, the first show to use the new curtains.</p>
      <h2>The 1990s and beyond</h2>
      <p>Highlights include <em>Harvey</em>, which drew a record 750 patrons despite a blizzard on opening night, <em>Mark of Cain</em> (1994), <em>Beauty and the Beast</em>, and <em>Opening Night</em>, winner of three awards at the 1993 North Island Zone Drama Festival.</p>
      <p>A later bequest from Helen Ford funded a major renovation of the front of house, now the <a href="helen-ford.html">Helen Ford Lobby</a>.</p>
      <div class="note">Adapted from <em>Portal Players Dramatic Society and the Capitol Theatre: A Brief History</em>, a 20th-anniversary project (1999). With thanks to the Alberni Valley Museum &amp; Photographic Archives, Joan Frohn-Nielsen, Pam Aspinall, Cindy Solda and Harold Warren.</div>
    </div>
    <aside class="stack">
      <figure style="margin:0"><img src="img/opening-day-1936.jpg" alt="The Capitol Theatre on opening day, May 11, 1936" width="1260" height="1562" loading="lazy" style="filter:sepia(.25)"><figcaption style="font-size:14px;color:var(--ink-2);margin-top:8px;font-style:italic;font-family:var(--serif)">Opening day, May 11, 1936. Photo: A. Joseph Clegg, courtesy of the Alberni Valley Museum.</figcaption></figure>
      <div class="box"><h3>At a glance</h3><dl><dt>1914</dt><dd>Port Theatre opens</dd><dt>1936</dt><dd>The Capitol opens</dd><dt>1978</dt><dd>Portal Players founded</dd><dt>1989</dt><dd>PPDS buys the Capitol</dd><dt>Today</dt><dd>230 seats, volunteer-run</dd></dl></div>
      <div class="box dark"><h3 style="color:#F3EEE4">Past seasons</h3><p>Every production we know of, from 1988 to today.</p><a href="#past-seasons"><b>See the list →</b></a></div>
      <div class="box"><h3>Helen Ford</h3><p>The generous bequest behind the renovation of our theatre and the Helen Ford Lobby.</p><a href="helen-ford.html"><b>Meet Helen Ford →</b></a></div>
    </aside>
  </div>
</section>'''
    body += seasons.render()
    # Sponsor thank-yous: the column balancer spreads these through the Past Seasons columns
    pool=''.join(f'<div class="ps-sp"><div class="ps-sp-h">Thank you to<br>marquee sponsor</div>{sponsor_logo(x, "ps-sp-logo")}</div>' for x in SPONSORS)
    body += f'<div class="ps-sp-pool" hidden>{pool}</div>'
    page('history.html', 'History of The Capitol Theatre, Port Alberni · Since 1936', 'The story of The Capitol Theatre in Port Alberni, from its 1936 opening to Portal Players Dramatic Society, with our productions since 1978 and the festivals we’ve hosted.', 'portal-players.html', body, BALANCE_JS + ARCHIVE_JS)

def build_helen():
    body = page_head('The Helen Ford Lobby', 'Helen Ford', '', [('history.html', 'Our history'), (None, 'Helen Ford')])
    body += '''
<section class="block">
  <div class="wrap">
    <div class="prose" style="max-width:820px">
      <figure style="float:left;margin:6px 32px 20px 0;width:175px">
        <img src="img/helen-ford.jpg" alt="Helen and Armour Ford at their home at Sproat Lake." width="175" height="296" style="box-shadow:0 12px 26px rgba(60,40,20,.25)">
        <figcaption style="font-family:var(--serif);font-style:italic;font-size:14px;color:var(--ink-2);margin-top:10px">Helen and Armour Ford at their home at Sproat Lake.</figcaption>
      </figure>
      <p>Helen Ford’s generosity included a bequest to enhance the local theatre community with a performing arts space. Ultimately, this bequest was used to completely renovate The Capitol Theatre – and especially the front of house, lobby, concession area, costume room, public washrooms, members lounge &amp; furnishings, and tech room. It is in her honour that we have named our front of house the Helen Ford Lobby.</p>
      <p>Bequest funds also helped to leverage additional grants from Cultural Spaces Canada, The Province of BC, and the Vancouver Foundation to aid in this renovation work. Individual donations have also contributed to the completion work of The Capitol Theatre. Additional renovations included a makeover of the green room, installation of a new roof, enhancement of the lighting and sound systems, creation of a proper office space &amp; equipment, a total refit of the stage curtains &amp; hardware, implementation of an electronic box office with reserved seating, and the wondrous front exterior which features a new entrance canopy and marquee sign.</p>
      <p>Portal Players Dramatic Society sincerely thanks Helen Ford and the estate for their generosity in allowing this work to take place. The Capitol Theatre is now, truly, “Home of the Performing Arts” in Port Alberni.</p>
      <hr style="clear:both;border:0;border-top:1px solid var(--rule);margin:36px 0">
      <h2>About Helen Ford</h2>
      <p>Helen Ford first saw the Alberni Valley in 1926 when her father purchased the Sproat Lake Logging Co. and renamed it Sproat Lake Sawmills. She loved the lake and determined to spend as much time as possible there. This was easy because her parents were living at Kleecoot. She built herself a small cabin across Stirling Arm and gradually fitted into the community. World War II found her enlisted in the Canadian Women’s Army Corp as an officer. In 1946 she was awarded an M.B.E. for her Service.</p>
      <p>Following her marriage to Armour Ford in 1953 they came to Sproat Lake to take up permanent residence. Armour was called to the bar in British Columbia and practiced law locally until his retirement. However, it was as a community-minded couple that the Fords made a very special contribution to their adopted home. Helen was active in the Women’s Auxiliary to the West Coast General Hospital, a founding member of the Community Arts Council, an elected member of the Board for School District #70, and a member of the Mt. Klitsa Garden Club. Armour’s name appears as a supporter of the Naval Cadets and for many years was the treasurer of the Alberni District Historical Society.</p>
      <p>Prior to 1965, Helen, Ketha Adams, and a few other like-minded citizens had serious concerns for the documentation of the History of the Alberni Valley. They began collecting artifacts and archival material, and persuaded the Mayors of the twin citys, Les Hammer and Fred Bishop to support their cause. The A.D.H.S. came into being in 1965. What was needed next was a museum to hold the growing collection. That became a reality in 1972, to be followed in 1983 by an expansion. This expansion allowed the Archival Collection to be moved from a totally inadequate workshop in the old Army Camp Fire Hall to a safe venue in the new space.</p>
      <p>Helen’s interest in the indigenous community was genuine and out of it grew many personal friendships. Her support of cultural events and local organizations was on going and frequently very low key. In 1983 Helen and Armour Ford were named “Citizens of the Year”, a well-deserved acknowledgement of their presence among us.</p>
      <p>From the little cabin Helen built to use on her frequent visits to Sproat Lake, to the larger home she and Armour built on the same property across from their residence on Stirling Arm Drive, Helen made good her promise to herself “live at the Lake”. In due course, this 130 acres of land, complete with a waterfall, was given to the people of British Columbia as a day-use Park. Fossli, a waterfall in a meadow, now became a small paradise for those who hike into it or arrive by boat.</p>
      <p>Helen’s health began to fail following the death of Armour, and she herself passed away in May of 1997 at age 91. But her kindness was not yet over. In her will, she bequeathed to the A.D.H.S. a sum of money, documents, books, and artifacts which have spread out to continue to bless us all. Helen Lake up on Porter Ridge is named in her memory.</p>
      <p>Thank you Helen.</p>
      <p><em>Courtesy Alberni District Historical Society</em></p>
    </div>
  </div>
</section>'''
    page('helen-ford.html', 'Helen Ford · The Capitol Theatre, Port Alberni', 'Helen Ford’s generous bequest renovated The Capitol Theatre in Port Alberni. The front of house is named the Helen Ford Lobby in her honour.', 'portal-players.html', body)

def build_board():
    board = [('President', 'Liane Fitzpatrick'), ('Vice-President', 'Diena Tyne'), ('Treasurer', 'Meloney Edghill'), ('Secretary', 'Brent Ronning'),
             ('Directors at Large', 'Ojas Cats, Branden Chase, Nicole Foster, Drew Waveryn, Peter Wienold')]
    comm = [('Representative to Theatre BC', 'Nicole Foster'), ('Artistic Direction Committee Chair', 'Peter Wienold'), ('Finance Committee Chair', 'Meloney Edghill'), ('Play Reading Committee', 'Nicole Foster, Brent Ronning')]
    tr = lambda rows: ''.join(f'<tr><th scope="row" style="font-family:var(--sans);font-size:16px;letter-spacing:0;text-transform:none;color:var(--ink)">{a}</th><td>{b}</td></tr>' for a, b in rows)
    body = page_head('Portal Players', 'Board &amp; Governance', 'Portal Players is run by a volunteer board elected by our members each September.', [('portal-players.html', 'Portal Players'), (None, 'Board &amp; governance')])
    body += f'''
<section class="block">
  <div class="wrap layout">
    <div class="main prose">
      <h2>2026–27 Board of Directors</h2>
      <div class="table-box"><table class="people"><tbody>{tr(board)}</tbody></table></div>
      <h2>Committees &amp; representatives</h2>
      <div class="table-box"><table class="people"><tbody>{tr(comm)}</tbody></table></div>
      <h2>Annual General Meeting</h2>
      <p>The next AGM will be held in <strong>September 2027</strong> at The Capitol Theatre. The date will be announced to members. To vote, you must be a <a href="membership.html">member</a> in good standing. To stand for election, you must have been a member in good standing for 180 days before the meeting (bylaws, section H).</p>
      <h2>Constitution &amp; bylaws</h2>
      <ul class="docs">
        <li><div><b>PPDS Constitution</b><span>For transition to the new Societies Act, September 2018</span></div><a href="docs/ppds-constitution-2018.pdf" target="_blank">View PDF →</a></li>
        <li><div><b>PPDS Bylaws</b><span>Amended by special resolution, AGM, September 30, 2020</span></div><a href="docs/ppds-bylaws-2020.pdf" target="_blank">View PDF →</a></li>
      </ul>
      <h2>Board meeting minutes</h2>
      <p>Board meeting minutes are available to members on request. Email <a href="mailto:capitoltheatre@shaw.ca?subject=Board%20minutes%20request">capitoltheatre@shaw.ca</a>.</p>
    </div>
    <aside class="stack">
      <div class="box"><h3>Contact the board</h3><p>Email <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a> or call 250-723-1195.</p></div>
      <div class="box"><h3>Vision &amp; mission</h3><p>Why Portal Players exists and what we do.</p><a href="portal-players.html"><b>Who we are →</b></a></div>
    </aside>
  </div>
</section>'''
    page('board.html', 'Board & Governance · Portal Players, Port Alberni', 'Board of directors, committees, constitution and bylaws of Portal Players Dramatic Society, the volunteer society that runs The Capitol Theatre in Port Alberni.', 'portal-players.html', body)

def build_visit():
    body = page_head('Plan your visit', 'Visit &amp; Contact', 'Everything you need for a night at the Capitol.', [(None, 'Visit &amp; contact')])
    body += f'''
<section class="map-band" aria-label="Map">
  <iframe title="Map showing The Capitol Theatre, 4904 Argyle Street, Port Alberni" src="https://www.google.com/maps?q=Capitol+Theatre,+4904+Argyle+Street,+Port+Alberni,+BC&amp;z=16&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" tabindex="-1" aria-hidden="true"></iframe>
  <a class="map-link" href="{MAP_URL}" target="_blank" rel="noopener" aria-label="Open The Capitol Theatre, 4904 Argyle Street, in Google Maps"><span>4904 Argyle Street, Port Alberni · Open in Google Maps →</span></a>
</section>
<section class="block">
  <div class="wrap">
    <div class="cards">
      <div class="box"><h3>Find us</h3><p>4904 Argyle Street<br>Port Alberni, BC V9Y 1V7<br>At the corner of 4th Avenue and Argyle Street.</p><a href="{MAP_URL}"><b>Open in Google Maps →</b></a></div>
      <div class="box"><h3>Box office</h3><p>Opens one hour before every Portal Players production.</p><p>We accept cash, debit, Mastercard and Visa.</p></div>
      <div class="box"><h3>Parking</h3><p>Street parking is available around the theatre on Argyle Street, 4th Avenue and nearby streets.</p></div>
      <div class="box"><h3>Accessibility</h3><p>A ramp leads to the main lobby doors on Argyle Street. Need a hand on arrival? Call 250-723-1195 ahead of the show.</p><p>Accessible seating and an accessible washroom are available.</p></div>
      <div class="box"><h3>Visiting shows</h3><p>For touring acts and rentals, tickets and door times are handled by each presenter. Check the show page for details.</p></div>
      <div class="box"><h3>During the show</h3><p>No photos or video during performances, please.</p><p>Late seating is discouraged, but may be accommodated on occasion.</p></div>
    </div>
  </div>
</section>
<section class="block" id="contact" style="padding-top:0">
  <div class="wrap layout">
    <div class="main prose">
      <h2>Contact us</h2>
      <p>Call <a href="tel:2507231195">250-723-1195</a> or email <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a>. For rentals, use our <a href="rentals.html#enquire">booking enquiry form</a>.</p>
      <form class="form" action="{FORM_ACTION}" method="post"><input type="hidden" name="form" value="contact"><input type="hidden" name="t" value=""><div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_url" tabindex="-1" autocomplete="off"></label></div>
        <label>Your name<input name="name" autocomplete="name" required></label>
        <label>Email<input type="email" name="email" autocomplete="email" required></label>
        <label class="full">Subject<select name="subject"><option>General question</option><option>Tickets</option><option>Membership</option><option>Volunteering</option><option>Sponsorship</option><option>Rentals</option></select></label>
        <label class="full">Message<textarea name="message" required></textarea></label>
        <div class="full"><button class="btn btn-solid" type="submit" style="border:0;cursor:pointer">Send message</button></div>
      </form>{FORM_JS}
    </div>
    <aside class="stack">
      <div class="box"><h3>Follow us</h3><p>Show news, photos and announcements on our public Facebook page.</p><a href="https://www.facebook.com/CapitolTheatrePortAlberni"><b>The Capitol Theatre on Facebook →</b></a><a href="https://www.instagram.com/at.the.capitol.theatre/"><b>@at.the.capitol.theatre on Instagram →</b></a><p>Watch clips and videos from our productions.</p><a href="https://www.youtube.com/@PortalPlayers"><b>Portal Players on YouTube →</b></a></div>
      <div class="box dark"><h3 style="color:#F3EEE4">Mailing address</h3><p>The Capitol Theatre<br>Portal Players Dramatic Society<br>4904 Argyle Street<br>Port Alberni, BC V9Y 1V7</p></div>
    </aside>
  </div>
</section>'''
    page('visit.html', 'Visit & Contact · The Capitol Theatre, Port Alberni', 'Find The Capitol Theatre at 4904 Argyle Street, Port Alberni: box office, parking, accessibility, directions and how to contact Portal Players.', 'visit.html', body, jsonld=[THEATRE_LD])

PACKAGES = [
    ('Patron', 'Individual', '$120', ['One Season Ticket', 'Patron Thank You listing', 'Membership in Portal Players']),
    ('Stage Crew', '', '$220', ['Two Season Tickets', 'Patron Thank You listing', 'Family Membership in Portal Players']),
    ('Tech Crew', '', '$550', ['Four Season Tickets', 'Patron Thank You listing', 'Logo on our Lobby Display Screen', 'Logo on our Show Posters', 'Small Ad in Show Programs']),
    ('Stage Manager', '', '$1,000', ['Four Season Tickets', 'Patron Thank You listing', 'Logo on our Lobby Display Screen', 'Logo on our Show Posters', 'Business named in pre-show announcement', 'Medium Ad in Show Programs']),
    ('Director', '', '$2,500', ['Six Season Tickets', 'Patron Thank You listing', 'Logo on our Lobby Display Screen', 'Lobby Display Space to promote your business (info table available on request)', 'Large Logo on our Show Posters', 'Business named in pre-show announcement', 'Business recognition in our social posts', 'Large Ad in Show Programs']),
    ('Producer', '', '$3,000+', ['Eight Season Tickets', 'Patron Thank You listing', 'Digital Advertisement on our Lobby Display Screen', 'Lobby Display Space to promote your business (info table available on request)', 'Large Logo on our Show Posters', 'Business named in pre-show announcement', 'Business recognition in our social posts', 'Largest Ad in Show Programs']),
]

def build_sponsor():
    cards=''
    for name, sub, price, perks in PACKAGES:
        top = name in ('Director', 'Producer')
        lis=''.join(f'<li>{x}</li>' for x in perks)
        subt = f' <span style="font-family:var(--sans);font-size:15px;font-weight:400;color:var(--ink-2)">({sub})</span>' if sub else ''
        style = ' style="border:2px solid var(--red)"' if top else ''
        cards += f'''<div class="box"{style}><div class="eyebrow">{'Top tier' if name=='Producer' else 'Partnership package'}</div><h3 style="font-size:28px">{name}{subt}</h3><p style="font-family:var(--marquee);font-weight:900;font-size:52px;color:var(--red);line-height:1">{price}</p><ul style="margin:0;padding-left:20px;color:var(--ink-2);font-size:16px;display:flex;flex-direction:column;gap:4px">{lis}</ul></div>'''
    opts=''.join(f'<option>{n} ({p})</option>' for n,_,p,_ in PACKAGES)
    body = page_head('Sponsor Our Season', 'Partnership Packages', 'Our audiences and members are your customers. Partner with Portal Players and turn our promotion into your promotion.', [('get-involved.html', 'Get Involved'), (None, 'Sponsor our season')])
    body += f'''
<section class="block">
  <div class="wrap">
    <div class="sp-band-page">
      <div class="sb-head">Thank you to our marquee sponsors</div>
      <div class="sb-row">{''.join(sponsor_logo(x) for x in SPONSORS)}</div>
    </div>
    <div class="cards four" style="margin-bottom:56px">
      <div><h3 style="font-size:22px">Your customers are here</h3><p style="color:var(--ink-2);font-size:16px;margin:8px 0 0">The Capitol hosts events all season, and our promotion is seen throughout the Alberni Valley.</p></div>
      <div><h3 style="font-size:22px">Support the arts</h3><p style="color:var(--ink-2);font-size:16px;margin:8px 0 0">Keep the performing arts alive here, and show you value a vibrant, well-rounded community.</p></div>
      <div><h3 style="font-size:22px">Community involvement</h3><p style="color:var(--ink-2);font-size:16px;margin:8px 0 0">People notice and respect businesses that give back to the community that supports them.</p></div>
      <div><h3 style="font-size:22px">Great value</h3><p style="color:var(--ink-2);font-size:16px;margin:8px 0 0">A year-long partnership costs less than a single ad in most other media.</p></div>
    </div>
    <div class="head"><div><div class="eyebrow">2026–27 season</div><h2>Choose your package</h2></div></div>
    <div class="cards">{cards}</div>
    <p style="font-size:15px;color:var(--ink-2);margin-top:18px">Every package includes season tickets to our three Portal Players productions.</p>
  </div>
</section>
<section class="block" style="padding-top:0" id="join">
  <div class="wrap layout">
    <div class="main prose">
      <h2>Become a partner</h2>
      <p>Pay by <strong>e-Transfer</strong> to <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a>, or by <strong>Visa or Mastercard</strong> (drop in to process your payment). Additional donations are welcome with any package.</p>
      <p>Or send us your details and we'll be in touch:</p>
      <form class="form" action="{FORM_ACTION}" method="post"><input type="hidden" name="form" value="sponsor"><input type="hidden" name="t" value=""><div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_url" tabindex="-1" autocomplete="off"></label></div>
        <label>Business<input name="business" autocomplete="organization"></label>
        <label>Contact name<input name="contact" autocomplete="name" required></label>
        <label>Email<input type="email" name="email" autocomplete="email" required></label>
        <label>Phone<input type="tel" name="phone" autocomplete="tel"></label>
        <label>Website<input name="website" autocomplete="url"></label>
        <label>Package<select name="package">{opts}<option>Additional donation</option></select></label>
        <label class="full">Name to print in our Thank You listing<input name="thankyou"></label>
        <div class="full"><button class="btn btn-solid" type="submit" style="border:0;cursor:pointer">Send partnership request</button></div>
      </form>{FORM_JS}
    </div>
    <aside class="stack">
      <div class="box dark"><h3 style="color:#F3EEE4">Questions?</h3><p>Email <a href="mailto:capitoltheatre@shaw.ca?subject=Sponsorships">capitoltheatre@shaw.ca</a> with the subject line <strong style="color:#F3EEE4">Sponsorships</strong>, attention Diena.</p><p>Or call 250-723-1195.</p></div>
      <div class="box"><h3>A registered charity</h3><p>Portal Players Dramatic Society is a federally registered charitable organization and a provincially registered non-profit society. Cash donations are tax deductible. Charitable registration no. 89081 5442 RR0001.</p></div>
      <div class="box"><h3>Sponsorship pays off</h3><p style="font-size:15px">When our 2009 sponsorship drive passed its $20,000 goal, theatre manager Elliot Drew kept his promise and went bald.</p><figure class="ar-vid"><button type="button" class="ar-yt" data-yt="Zj_xehghKdc" data-start="" aria-label="Play video: Good Sponsorships = Bald Elliot!"><img src="https://i.ytimg.com/vi/Zj_xehghKdc/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><span class="ar-play" aria-hidden="true"></span></button><figcaption>Good Sponsorships = Bald Elliot! <span class="ar-src">· PortalPlayers, 2010 · <a href="https://www.youtube.com/watch?v=Zj_xehghKdc" target="_blank" rel="noopener">YouTube</a></span></figcaption></figure></div>
      <div class="box" style="text-align:center"><h3>Thank you, marquee sponsors</h3><div class="sp-row light">{''.join(sponsor_logo(x) for x in SPONSORS)}</div><p style="font-size:14px">{' · '.join(x[0] for x in SPONSORS)}</p></div>
    </aside>
  </div>
</section>'''
    page('sponsor.html', 'Sponsor Our Season · Portal Players, Port Alberni', 'Partner with Portal Players at The Capitol Theatre in Port Alberni. Packages from $120 to $3,000+ include season tickets, logo placement, programme ads and lobby display.', 'get-involved.html', body, ARCHIVE_JS)

# ------------------------------------------------------------------ live-only files
# Old WordPress addresses (atthecapitol.org/?page_id=… and ?p=…) and where they now live.
OLD_PAGES = {'84': 'tickets.html', '26': 'whats-on.html', '2': 'portal-players.html', '66': 'visit.html',
             '51': 'membership.html', '90': 'board.html', '1163': 'portal-players.html', '92': 'board.html',
             '69': 'history.html', '71': 'helen-ford.html'}
OLD_POSTS = {'2676': 'season.html', '2673': 'show-killer-bands-from-outer-space.html',
             '2668': 'show-comic-strippers.html', '2640': 'show-improv-comedy-rumble.html',
             '2650': 'show-dreams-arrival.html', '2066': 'get-involved.html', '2168': 'membership.html'}

def build_404():
    body = f'''<section class="block">
  <div class="wrap prose" style="max-width:760px">
    <div class="eyebrow">Page not found</div>
    <h1 style="font-size:clamp(36px,5vw,56px);margin:10px 0 16px">This scene isn&#39;t in the script</h1>
    <p>The page you were looking for has moved or no longer exists. Our website has a new look, so some old links no longer work.</p>
    <p><a class="btn btn-solid" href="whats-on.html">See what&#39;s on</a> &nbsp; <a href="index.html"><b>Go to the home page →</b></a></p>
  </div>
</section>'''
    page('404.html', 'Page not found · The Capitol Theatre', 'Page not found.', '', body, base=True)

def build_form_pages():
    """Pages send.php redirects to after a form is submitted (unlisted, not in the sitemap)."""
    thanks = f'''<section class="block">
  <div class="wrap prose" style="max-width:760px">
    <div class="eyebrow">Message sent</div>
    <h1 style="font-size:clamp(36px,5vw,56px);margin:10px 0 16px">Thank you!</h1>
    <p id="thx-line">Your message is on its way to The Capitol Theatre. We&#39;ll get back to you by email as soon as we can, usually within a few days.</p>
    <p>If it&#39;s urgent, call us at <a href="tel:2507231195">250-723-1195</a>.</p>
    <p><a class="btn btn-solid" href="whats-on.html">See what&#39;s on</a> &nbsp; <a href="index.html"><b>Back to the home page →</b></a></p>
  </div>
</section>
<script>(function(){{var f=(location.search.match(/form=(\\w+)/)||[])[1],m={{rental:'Your booking enquiry is on its way to The Capitol Theatre. We&#39;ll be in touch by email about availability and rates, usually within a few days.',sponsor:'Your partnership request is on its way to The Capitol Theatre. Thank you for supporting Portal Players! We&#39;ll be in touch by email soon.'}};if(m[f])document.getElementById('thx-line').innerHTML=m[f];}})();</script>'''
    page('thanks.html', 'Thank you · The Capitol Theatre', 'Message sent.', '', thanks)
    err = f'''<section class="block">
  <div class="wrap prose" style="max-width:760px">
    <div class="eyebrow">Message not sent</div>
    <h1 style="font-size:clamp(36px,5vw,56px);margin:10px 0 16px">Sorry, something went wrong</h1>
    <p>We couldn&#39;t send your message. Please check that your name and email address are filled in and try again, or email us directly at <a href="mailto:capitoltheatre@shaw.ca">capitoltheatre@shaw.ca</a> or call <a href="tel:2507231195">250-723-1195</a>.</p>
    <p><a class="btn btn-solid" href="javascript:history.back()">Go back to the form</a></p>
  </div>
</section>'''
    page('form-error.html', 'Message not sent · The Capitol Theatre', 'Message not sent.', '', err)

SEND_PHP = r'''<?php
// Website form handler for atthecapitol.org (generated by src/build.py; edit there, not here).
// Receives the Contact, Rental enquiry and Sponsorship forms and emails them to the theatre.
$TO      = 'capitoltheatre@shaw.ca';
$FROM    = 'The Capitol Theatre website <website@atthecapitol.org>';
$SITE    = 'https://atthecapitol.org/';
$LOG     = dirname(__DIR__) . '/form-submissions.log';   // backup copy, outside the public website folder
date_default_timezone_set('America/Vancouver');
if (!function_exists('mb_substr')) { function mb_substr($s, $a, $b) { return substr($s, $a, $b); } }

function back($page, $form = '') { global $SITE; header('Location: ' . $SITE . $page . ($form ? '?form=' . $form : ''), true, 303); exit; }
function clean($v, $max = 300) { $v = trim(str_replace(["\r", "\n"], ' ', (string)$v)); return mb_substr($v, 0, $max); }
function body($v, $max = 5000) { return mb_substr(trim(str_replace("\r", '', (string)$v)), 0, $max); }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') back('');
$form = $_POST['form'] ?? '';
$forms = [
  'contact' => ['Website message', [['name','Name'],['email','Email'],['subject','Subject'],['message','Message']]],
  'rental'  => ['Rental enquiry',  [['name','Name'],['organisation','Organisation'],['email','Email'],['phone','Phone'],['type','Type of event'],['dates','Preferred date(s)'],['details','About the event']]],
  'sponsor' => ['Sponsorship request', [['business','Business'],['contact','Contact name'],['email','Email'],['phone','Phone'],['website','Website'],['package','Package'],['thankyou','Name for the Thank You listing']]],
];
if (!isset($forms[$form])) back('form-error');

// Spam checks: hidden trap field must be empty; form must not be submitted within 3 seconds of loading; not too many links
$why = '';
if (trim($_POST['company_url'] ?? '') !== '') $why = 'trap field filled';
// The page's script stamps the time the form was opened; bots that don't run scripts send it empty.
$t = (int)($_POST['t'] ?? 0); $age = round(microtime(true) * 1000) - $t;
if (!$why && $t <= 0) $why = 'no page-load stamp (script not run)';
if (!$why && $age < 4000) $why = 'sent within 4 seconds';
if (!$why && $age > 3 * 86400000) $why = 'stale page-load stamp';
// Bot-style names: one run-together word with a capital in the middle (e.g. WalterHic, DanielBesia, myxhSi)
$nm = trim((string)($_POST['name'] ?? ($_POST['contact'] ?? '')));
if (!$why && preg_match('~^(?!(Mc|Mac|De|Di|Da|Du|La|Le|Van|Von)[A-Z])[A-Za-z]*[a-z][A-Z][a-z]+$~', $nm)) $why = 'bot-style name';
if (!$why && preg_match('~[\x{0400}-\x{04FF}]~u', implode(' ', array_map('strval', $_POST)))) $why = 'Cyrillic text';
$all = implode(' ', array_map('strval', $_POST));
if (!$why && preg_match_all('~https?://|www\.~i', $all) > 2) $why = 'too many links';
if ($why) {   // pretend success so bots learn nothing; keep a copy in the log in case a real person is caught
  @file_put_contents($LOG, "==== " . date('c') . " | BLOCKED ($why) | $form | " . clean($nm, 80) . " <" . clean($_POST['email'] ?? '', 120) . ">\n", FILE_APPEND | LOCK_EX);
  back('thanks', $form);
}

$email = clean($_POST['email'] ?? '', 200);
$who   = clean($_POST['name'] ?? ($_POST['contact'] ?? ''), 120);
if ($who === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) back('form-error');
if ($form === 'contact' && trim($_POST['message'] ?? '') === '') back('form-error');

[$title, $fields] = $forms[$form];
$lines = [];
foreach ($fields as [$key, $label]) {
  $v = in_array($key, ['message', 'details']) ? body($_POST[$key] ?? '') : clean($_POST[$key] ?? '');
  if ($v === '') continue;
  $lines[] = in_array($key, ['message', 'details']) ? "$label:\n$v\n" : "$label: $v";
}
$extra = $form === 'contact' ? clean($_POST['subject'] ?? '') : ($form === 'rental' ? clean($_POST['type'] ?? '') : clean($_POST['package'] ?? ''));
$subject = $title . ($extra ? ": $extra" : '') . " from " . ($form === 'sponsor' && !empty($_POST['business']) ? clean($_POST['business'], 80) : $who);
$text = "Sent from the atthecapitol.org $title form on " . date('l, F j, Y \a\t g:i a') . ".\nReply to this email to answer $who directly.\n\n" . implode("\n", $lines) . "\n";

$headers = "From: $FROM\r\nReply-To: $who <$email>\r\nContent-Type: text/plain; charset=UTF-8\r\nX-Mailer: atthecapitol.org";
$ok = mail($TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', $text, $headers, '-fwebsite@atthecapitol.org');
@file_put_contents($LOG, "==== " . date('c') . " | " . ($ok ? 'sent' : 'MAIL FAILED') . " | $subject\n$text\n", FILE_APPEND | LOCK_EX);
back($ok ? 'thanks' : 'form-error', $form);
'''

def build_live_extras():
    build_404()
    open(os.path.join(OUT, 'send.php'), 'w').write(SEND_PHP)
    pages = sorted(f for f in os.listdir(OUT) if f.endswith('.html') and f != '404.html' and f not in UNLISTED)
    pages.sort(key=lambda f: (f != 'index.html', f))
    import subprocess
    try:
        changed = subprocess.run(['git', 'log', '-1', '--format=%cs'], cwd=HERE, capture_output=True, text=True).stdout.strip() or TODAY.isoformat()
    except Exception:
        changed = TODAY.isoformat()
    daily = {'index.html', 'whats-on.html', 'tickets.html'} | {f'show-{e["slug"]}.html' for e in EVENTS}
    lastmod = lambda f: TODAY.isoformat() if f in daily else min(changed, TODAY.isoformat())
    urls = ''.join(f'  <url><loc>{SITE_URL}{"" if f == "index.html" else f[:-5]}</loc><lastmod>{lastmod(f)}</lastmod></url>\n' for f in pages)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n')
    b = SITE_BASE
    rules = []
    for pid, dest in OLD_PAGES.items():
        rules.append(f'RewriteCond %{{QUERY_STRING}} (^|&)page_id={pid}(&|$)\nRewriteRule ^(index\\.php)?$ {b}{dest[:-5]}? [R=301,L]')
    for pid, dest in OLD_POSTS.items():
        rules.append(f'RewriteCond %{{QUERY_STRING}} (^|&)p={pid}(&|$)\nRewriteRule ^(index\\.php)?$ {b}{dest[:-5]}? [R=301,L]')
    rules.append(f'# Any other old post or page\nRewriteCond %{{QUERY_STRING}} (^|&)p=[0-9]+(&|$)\nRewriteRule ^(index\\.php)?$ {b}whats-on? [R=301,L]')
    rules.append(f'RewriteCond %{{QUERY_STRING}} (^|&)(page_id|author|cat|m)=\nRewriteRule ^(index\\.php)?$ {b}? [R=301,L]')
    rules.append(f'# Images that changed format\nRewriteRule ^img/(pen-pals|comic-strippers|opening-day-1936)\\.png$ {b}img/$1.jpg [R=301,L]')
    rules.append(f'# Old links to the bylaws and constitution PDFs\nRewriteRule ^wp-content/uploads/2020/10/2020\\.09\\.30-PPDS-Bylaw-Revisions\\.pdf$ {b}docs/ppds-bylaws-2020.pdf [R=301,L]\nRewriteRule ^wp-content/uploads/.*PPDS-Constitution.*\\.pdf$ {b}docs/ppds-constitution-2018.pdf [R=301,L]')
    rules.append(f'# Cancelled events: send old links to What\'s On\nRewriteRule ^show-no-god-below(\\.html)?$ {b}whats-on [R=301,L]\nRewriteRule ^show-pictures-with-santa(\\.html)?$ {b}show-photos-with-santa [R=301,L]')
    rules.append(f'# Old WordPress folders and feeds\nRewriteRule ^(wp-admin|wp-login\\.php|wp-content|wp-includes|feed|comments)(/.*)?$ {b} [R=301,L]')
    ht = f'''# The Capitol Theatre: atthecapitol.org (generated by src/build.py; edit there, not here)
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 {b}404.html

<IfModule mod_rewrite.c>
RewriteEngine On
RewriteBase {b}

# Always use https, and drop "www." (keeps whichever address was used, e.g. new.atthecapitol.org for previews)
RewriteCond %{{HTTP_HOST}} ^www\\.(.+)$ [NC]
RewriteRule ^(.*)$ https://%1{b}$1 [R=301,L]
RewriteCond %{{HTTPS}} !=on
RewriteRule ^(.*)$ https://%{{HTTP_HOST}}{b}$1 [R=301,L]

# Old WordPress links -> new pages
''' + '\n\n'.join(rules) + f'''

# Clean addresses: /visit.html -> /visit (and /index.html -> /)
RewriteCond %{{THE_REQUEST}} \\s/+(.*?/)?index\\.html[\\s?] [NC]
RewriteRule ^ {b}%1 [R=301,L]
RewriteCond %{{THE_REQUEST}} \\s/+([^?\\s]+?)\\.html[\\s?] [NC]
RewriteRule ^ /%1 [R=301,L]

# Drop a trailing slash on page addresses: /visit/ -> /visit
RewriteCond %{{REQUEST_FILENAME}} !-d
RewriteRule ^(.+)/$ {b}$1 [R=301,L]

# Serve /visit from visit.html
RewriteCond %{{REQUEST_FILENAME}} !-d
RewriteCond %{{REQUEST_FILENAME}}.html -f
RewriteRule ^(.+?)/?$ $1.html [L]
</IfModule>

# Compress pages, styles, scripts and text files before sending them
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css text/plain text/xml application/javascript text/javascript application/json application/xml image/svg+xml image/x-icon
</IfModule>

<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/html "access plus 10 minutes"
ExpiresByType text/css "access plus 1 year"
ExpiresByType image/png "access plus 1 month"
ExpiresByType image/jpeg "access plus 1 month"
ExpiresByType image/webp "access plus 1 month"
</IfModule>
'''
    open(os.path.join(OUT, '.htaccess'), 'w').write(ht)

# ---- Unlisted in-house pages: not in menus, footer, listings or sitemap; noindex; shared by link only.
WORKSHOPS_PAGE = 'workshops-ppds.html'
WORKSHOPS = [
    # (file, title, one-line description, format, status)
    ('workshop-producers-ppds.html', 'Producer’s Workshop',
     'What a producer does for a Portal Players show, from first proposal to closing night: budgets, schedules, the production team, publicity, tickets and front of house.',
     'Format to be confirmed: in person and/or self-directed online', 'In development'),
]
UNLISTED = {WORKSHOPS_PAGE, 'view.html', 'thanks.html', 'form-error.html'} | {w[0] for w in WORKSHOPS}
INHOUSE_NOTE = ('<div class="note" style="max-width:820px;margin-bottom:28px"><strong>For Portal Players members and participants.</strong> '
                'This page isn’t listed on the website. Please share the link only with people taking part, and not on public social media.</div>')

def build_workshops():
    cards = ''.join(f'''<div class="box" style="display:flex;flex-direction:column;gap:6px">
        <div class="eyebrow">{status}</div><h3 style="margin:0">{t}</h3><p>{d}</p>
        <p style="font-size:14px;color:var(--ink-2);margin:0">{fmt}</p>
        <a href="{f}" style="margin-top:auto"><b>Go to the workshop →</b></a></div>''' for f, t, d, fmt, status in WORKSHOPS)
    body = page_head('Portal Players · In-house', 'Workshops', 'Learning together: workshops for Portal Players members and volunteers.')
    body += f'''
<section class="block">
  <div class="wrap">
    {INHOUSE_NOTE}
    <div class="prose" style="max-width:820px"><p>These workshops help our members build the skills that put shows on The Capitol stage. Some sessions are given in person at the theatre; others you can work through on your own, at your own pace, with worksheets and slides you can download from each workshop’s page. More workshops will be added here as they are developed.</p></div>
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:24px;margin-top:28px">{cards}</div>
    <p style="margin-top:32px;font-size:15px">Questions about a workshop? Email <a href="mailto:capitoltheatre@shaw.ca?subject=Workshops">capitoltheatre@shaw.ca</a>.</p>
  </div>
</section>'''
    page(WORKSHOPS_PAGE, 'Workshops · Portal Players (in-house)', 'In-house workshops for Portal Players Dramatic Society members and volunteers.', '', body)
    for f, t, d, fmt, status in WORKSHOPS:
        b = page_head('Portal Players · Workshops', t, d, [(WORKSHOPS_PAGE, 'Workshops'), (None, t)])
        b += f'''
<section class="block">
  <div class="wrap">
    {INHOUSE_NOTE}
    <div class="prose" style="max-width:820px">
      <div class="box" style="margin-bottom:28px"><div class="eyebrow">{status}</div><h3 style="margin:4px 0 8px">Coming soon</h3><p style="margin:0">This workshop is being put together now. The outline, session details, worksheets and slides will appear on this page as they are ready.</p><p style="font-size:14px;color:var(--ink-2);margin:10px 0 0">{fmt}</p></div>
      <h2>What’s planned</h2>
      <ul><li><strong>Sessions:</strong> dates and times for any in-person sessions at The Capitol Theatre.</li><li><strong>Self-directed lessons:</strong> step-by-step material to work through at your own pace.</li><li><strong>Worksheets and slides:</strong> downloads to use during and after the workshop.</li></ul>
      <p><a href="{WORKSHOPS_PAGE}">← All workshops</a></p>
    </div>
  </div>
</section>'''
        page(f, f'{t} · Portal Players workshop (in-house)', d, '', b)

def main():
    css = open(os.path.join(HERE, 'base.css')).read() + EXTRA_CSS + seasons.CSS
    open(os.path.join(OUT, 'site.css'), 'w').write(css)
    global CSS_VER
    CSS_VER = hashlib.sha1(css.encode()).hexdigest()[:8]
    build_home(); build_whats_on(); build_shows(); build_season(); build_tickets()
    build_portal_players(); build_membership(); build_get_involved(); build_rentals()
    build_history(); build_stages(); build_helen(); build_board(); build_visit(); build_sponsor()
    build_workshops(); build_viewer(); build_form_pages()
    if not NOINDEX:
        build_live_extras()
    print(sorted(f for f in os.listdir(OUT) if f.endswith('.html')))

main()

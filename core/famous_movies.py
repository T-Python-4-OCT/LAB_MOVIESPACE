"""Sample data: 14 well-known real movies, their directors and five main cast members (used by `seed_hhmdb`).

Facts (title, year, director, cast) are real. Descriptions and biographies are short summaries
written for this project. Age ratings follow the US MPA rating: PG-13 -> 13+, R -> 18+.

Images: the posters and gallery stills are NOT the official ones. Official posters, film stills
and photos of real actors are copyrighted / show real people, so every image here is a free
Pexels photo chosen to match the film's mood, and the posters were composed from those photos
(see CREDITS.md). Real directors and actors are added without photos (the site shows their initial);
the project owner adds photos, posters and film stills with `python manage.py import_movie_images`.
"""

# name, bio
FAMOUS_DIRECTORS = [
    ("Christopher Nolan", "British-American filmmaker known for ambitious, puzzle-like blockbusters such as Memento, "
     "The Prestige, the Dark Knight trilogy and Oppenheimer, which won him the Academy Award for Best Director."),
    ("Lana & Lilly Wachowski", "American sibling filmmakers who wrote and directed The Matrix trilogy, "
     "as well as Bound and Cloud Atlas."),
    ("George Miller", "Australian filmmaker who created the Mad Max series in 1979. He also directed Babe: Pig in the City "
     "and the animated Happy Feet, which won the Oscar for Best Animated Feature."),
    ("Ridley Scott", "English director of genre-defining films including Alien, Blade Runner, Thelma & Louise, "
     "Gladiator and The Martian."),
    ("Frank Darabont", "Writer and director best known for his Stephen King adaptations — The Shawshank Redemption, "
     "The Green Mile and The Mist — and for developing the TV series The Walking Dead."),
    ("Robert Zemeckis", "American director of the Back to the Future trilogy, Who Framed Roger Rabbit and Cast Away. "
     "He won the Academy Award for Best Director for Forrest Gump."),
    ("James Cameron", "Canadian filmmaker behind The Terminator, Aliens, Titanic and the Avatar films. "
     "Titanic won eleven Academy Awards, including Best Picture and Best Director."),
    ("Damien Chazelle", "American writer-director of Whiplash and La La Land. He became the youngest winner of the "
     "Academy Award for Best Director, at 32."),
    ("Stanley Kubrick", "American filmmaker, one of the most influential in cinema history, who directed "
     "2001: A Space Odyssey, A Clockwork Orange, The Shining and Full Metal Jacket."),
    ("John Krasinski", "Actor turned director, famous as Jim Halpert in The Office. He co-wrote, directed and starred in "
     "A Quiet Place and its sequel."),
    ("Francis Ford Coppola", "American director of The Godfather trilogy, The Conversation and Apocalypse Now, "
     "and winner of five Academy Awards."),
    ("Wes Anderson", "American director known for his symmetrical, pastel-coloured style in films such as Rushmore, "
     "The Royal Tenenbaums, Moonrise Kingdom and The Grand Budapest Hotel."),
]

# name, bio
FAMOUS_ACTORS = [
    ("Leonardo DiCaprio", "American actor who starred in Titanic, Inception and The Wolf of Wall Street, and won the "
     "Academy Award for Best Actor for The Revenant."),
    ("Joseph Gordon-Levitt", "American actor known for 3rd Rock from the Sun, (500) Days of Summer, Looper and Inception."),
    ("Elliot Page", "Canadian actor, Oscar-nominated for Juno, who also starred in Inception and The Umbrella Academy."),
    ("Matthew McConaughey", "American actor who won the Academy Award for Best Actor for Dallas Buyers Club and starred "
     "in Interstellar and True Detective."),
    ("Anne Hathaway", "American actor known for The Devil Wears Prada, The Dark Knight Rises and Interstellar. "
     "She won an Oscar for Les Misérables."),
    ("Jessica Chastain", "American actor known for Zero Dark Thirty, Interstellar and The Martian, and Oscar winner for "
     "The Eyes of Tammy Faye."),
    ("Christian Bale", "English actor who played Batman in the Dark Knight trilogy and won an Oscar for The Fighter."),
    ("Heath Ledger", "Australian actor known for Brokeback Mountain. He received a posthumous Academy Award for his "
     "performance as the Joker in The Dark Knight."),
    ("Aaron Eckhart", "American actor who played Harvey Dent in The Dark Knight, and starred in Thank You for Smoking and Sully."),
    ("Keanu Reeves", "Canadian actor famous as Neo in The Matrix, and for Speed and the John Wick series."),
    ("Laurence Fishburne", "American actor who played Morpheus in The Matrix, with acclaimed roles in Boyz n the Hood "
     "and What's Love Got to Do with It."),
    ("Carrie-Anne Moss", "Canadian actor known as Trinity in The Matrix and for Christopher Nolan's Memento."),
    ("Tom Hardy", "English actor who played Max in Mad Max: Fury Road and Bane in The Dark Knight Rises, "
     "and starred in The Revenant and Venom."),
    ("Charlize Theron", "South African-American actor who played Furiosa in Mad Max: Fury Road and won the Academy Award "
     "for Best Actress for Monster."),
    ("Nicholas Hoult", "English actor known for About a Boy, Mad Max: Fury Road, The Favourite and the X-Men films."),
    ("Russell Crowe", "Actor who won the Academy Award for Best Actor as Maximus in Gladiator, and starred in "
     "A Beautiful Mind and L.A. Confidential."),
    ("Joaquin Phoenix", "American actor, Oscar-nominated as Commodus in Gladiator, who won Best Actor for Joker."),
    ("Connie Nielsen", "Danish actor who played Lucilla in Gladiator and Queen Hippolyta in Wonder Woman."),
    ("Tim Robbins", "American actor and director who played Andy Dufresne in The Shawshank Redemption and won an Oscar "
     "for Mystic River."),
    ("Morgan Freeman", "American actor famous for his voice and for Driving Miss Daisy, Se7en and The Shawshank Redemption. "
     "He won an Oscar for Million Dollar Baby."),
    ("Bob Gunton", "American actor who played Warden Norton in The Shawshank Redemption."),
    ("Tom Hanks", "American actor who won back-to-back Best Actor Oscars for Philadelphia and Forrest Gump, "
     "and voices Woody in Toy Story."),
    ("Robin Wright", "American actor known for The Princess Bride, Forrest Gump and House of Cards."),
    ("Gary Sinise", "American actor, Oscar-nominated as Lieutenant Dan in Forrest Gump, who also starred in Apollo 13."),
    ("Kate Winslet", "English actor who played Rose in Titanic and won the Academy Award for Best Actress for The Reader."),
    ("Billy Zane", "American actor who played Cal Hockley in Titanic."),
    ("Ryan Gosling", "Canadian actor known for Drive, La La Land, Blade Runner 2049 and Barbie."),
    ("Emma Stone", "American actor who won the Academy Award for Best Actress for La La Land, and again for Poor Things."),
    ("John Legend", "American singer-songwriter who played Keith in La La Land, and one of the few EGOT winners."),
    ("Jack Nicholson", "American actor who played Jack Torrance in The Shining and won three Academy Awards, including for "
     "One Flew Over the Cuckoo's Nest."),
    ("Shelley Duvall", "American actor who played Wendy Torrance in The Shining, and starred in 3 Women and Popeye."),
    ("Danny Lloyd", "Played young Danny Torrance in The Shining, one of his only film roles before he left acting."),
    ("Emily Blunt", "English actor known for The Devil Wears Prada, Edge of Tomorrow, A Quiet Place and Oppenheimer."),
    ("Millicent Simmonds", "Deaf American actor who played Regan Abbott in A Quiet Place, after her debut in Wonderstruck."),
    ("John Krasinski", "American actor famous as Jim Halpert in The Office, who also starred as Jack Ryan and as "
     "Lee Abbott in A Quiet Place."),
    ("Marlon Brando", "American actor who won Best Actor Oscars for On the Waterfront and The Godfather."),
    ("Al Pacino", "American actor who played Michael Corleone in The Godfather and won an Oscar for Scent of a Woman."),
    ("James Caan", "American actor, Oscar-nominated as Sonny Corleone in The Godfather, who also starred in Misery and Elf."),
    ("Ralph Fiennes", "English actor known for Schindler's List, The English Patient, the Harry Potter films "
     "and The Grand Budapest Hotel."),
    ("Tony Revolori", "American actor who played Zero in The Grand Budapest Hotel and Flash in the Spider-Man films."),
    ("Saoirse Ronan", "Irish-American actor known for Atonement, Brooklyn, Lady Bird and Little Women."),
    # supporting cast
    ("Marion Cotillard", "French actor who won the Academy Award for Best Actress for La Vie en Rose, and starred in "
     "Inception and The Dark Knight Rises."),
    ("Michael Caine", "English actor whose career spans seven decades, from Alfie and The Italian Job to Christopher "
     "Nolan's films. He won Oscars for Hannah and Her Sisters and The Cider House Rules."),
    ("Mackenzie Foy", "American actor who played young Murph in Interstellar."),
    ("Gary Oldman", "English actor who played Commissioner Gordon in the Dark Knight trilogy and won the Academy Award "
     "for Best Actor as Winston Churchill in Darkest Hour."),
    ("Hugo Weaving", "Actor known as Agent Smith in The Matrix, Elrond in The Lord of the Rings and V in V for Vendetta."),
    ("Joe Pantoliano", "American actor who played Cypher in The Matrix and Teddy in Memento."),
    ("Hugh Keays-Byrne", "Actor who played the villain in both the original Mad Max (Toecutter) and Mad Max: Fury Road "
     "(Immortan Joe)."),
    ("Zoë Kravitz", "American actor and singer who played Toast in Mad Max: Fury Road and Catwoman in The Batman."),
    ("Oliver Reed", "English actor known for Oliver! and Women in Love. Gladiator, in which he played Proximo, was his "
     "final film."),
    ("Richard Harris", "Irish actor who played Emperor Marcus Aurelius in Gladiator and Albus Dumbledore in the first two "
     "Harry Potter films."),
    ("William Sadler", "American actor who played Heywood in The Shawshank Redemption."),
    ("Clancy Brown", "American actor who played Captain Hadley in The Shawshank Redemption and the Kurgan in Highlander, "
     "and voices Mr. Krabs in SpongeBob SquarePants."),
    ("Sally Field", "American actor who played Forrest's mother in Forrest Gump and won Best Actress Oscars for "
     "Norma Rae and Places in the Heart."),
    ("Mykelti Williamson", "American actor who played Bubba in Forrest Gump, and starred in Heat and Fences."),
    ("Kathy Bates", "American actor who played Molly Brown in Titanic and won the Academy Award for Best Actress "
     "for Misery."),
    ("Bill Paxton", "American actor who played treasure hunter Brock Lovett in Titanic, and starred in Aliens, "
     "Apollo 13 and Twister."),
    ("Rosemarie DeWitt", "American actor who played Laura, Sebastian's sister, in La La Land."),
    ("J. K. Simmons", "American actor who won an Oscar for Whiplash and played J. Jonah Jameson in the Spider-Man films."),
    ("Scatman Crothers", "American actor and musician who played Dick Hallorann in The Shining."),
    ("Barry Nelson", "American actor who played hotel manager Stuart Ullman in The Shining. In 1954 he was the first "
     "actor to play James Bond, on television."),
    ("Noah Jupe", "English actor who played Marcus Abbott in A Quiet Place, and starred in Wonder and Ford v Ferrari."),
    ("Cade Woodward", "Played Beau, the youngest Abbott child, in A Quiet Place."),
    ("Robert Duvall", "American actor who played Tom Hagen in The Godfather and won the Academy Award for Best Actor "
     "for Tender Mercies."),
    ("Diane Keaton", "American actor who played Kay Adams in The Godfather films and won the Academy Award for "
     "Best Actress for Annie Hall."),
    ("Adrien Brody", "American actor who won Best Actor Oscars for The Pianist and The Brutalist, and played Dmitri in "
     "The Grand Budapest Hotel."),
    ("Willem Dafoe", "American actor who played Jopling in The Grand Budapest Hotel and the Green Goblin in Spider-Man."),
]

# title, slug, year, category, age rating, director, cast, description
FAMOUS_MOVIES = [
    ("Inception", "inception", 2010, "sci-fi", "13+", "Christopher Nolan",
     ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Elliot Page",
      "Tom Hardy", "Marion Cotillard"],
     "Dom Cobb is a thief who steals secrets from people's dreams. Offered a way home to his children, he takes one last, "
     "nearly impossible job: planting an idea in someone's mind instead of stealing one."),
    ("Interstellar", "interstellar", 2014, "sci-fi", "13+", "Christopher Nolan",
     ["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain",
      "Michael Caine", "Mackenzie Foy"],
     "With crops failing and Earth slowly becoming unlivable, a former NASA pilot leaves his family to lead a crew "
     "through a wormhole near Saturn in search of a new home for humanity."),
    ("The Dark Knight", "the-dark-knight", 2008, "action", "13+", "Christopher Nolan",
     ["Christian Bale", "Heath Ledger", "Aaron Eckhart",
      "Gary Oldman", "Michael Caine"],
     "Batman, Lieutenant Gordon and District Attorney Harvey Dent set out to dismantle Gotham's organised crime — "
     "until a criminal mastermind known as the Joker pushes the city and its heroes to the edge."),
    ("The Matrix", "the-matrix", 1999, "sci-fi", "18+", "Lana & Lilly Wachowski",
     ["Keanu Reeves", "Laurence Fishburne", "Carrie-Anne Moss",
      "Hugo Weaving", "Joe Pantoliano"],
     "A programmer who hacks by night under the name Neo is contacted by rebels who reveal the truth: the world he "
     "knows is a simulation built by machines to keep humanity asleep."),
    ("Mad Max: Fury Road", "mad-max-fury-road", 2015, "action", "18+", "George Miller",
     ["Tom Hardy", "Charlize Theron", "Nicholas Hoult",
      "Hugh Keays-Byrne", "Zoë Kravitz"],
     "In a desert wasteland ruled by the tyrant Immortan Joe, the drifter Max teams up with Imperator Furiosa as she "
     "drives a war rig full of escaped captives across the desert, with Joe's army in pursuit."),
    ("Gladiator", "gladiator", 2000, "action", "18+", "Ridley Scott",
     ["Russell Crowe", "Joaquin Phoenix", "Connie Nielsen",
      "Oliver Reed", "Richard Harris"],
     "Betrayed when the emperor's son Commodus seizes power, the Roman general Maximus loses his family and his "
     "freedom. Sold into slavery, he rises through the arenas as a gladiator to seek justice in Rome itself."),
    ("The Shawshank Redemption", "the-shawshank-redemption", 1994, "drama", "18+", "Frank Darabont",
     ["Tim Robbins", "Morgan Freeman", "Bob Gunton",
      "William Sadler", "Clancy Brown"],
     "Banker Andy Dufresne is sentenced to life in Shawshank prison for a murder he says he did not commit. "
     "Over two decades he builds a deep friendship with fellow inmate Red — and quietly holds on to hope."),
    ("Forrest Gump", "forrest-gump", 1994, "drama", "13+", "Robert Zemeckis",
     ["Tom Hanks", "Robin Wright", "Gary Sinise",
      "Sally Field", "Mykelti Williamson"],
     "Sitting at a bus stop, a kind-hearted man from Alabama tells strangers the story of his remarkable life — "
     "from college football and the Vietnam War to a shrimping business — and of his lifelong love for Jenny."),
    ("Titanic", "titanic", 1997, "romance", "13+", "James Cameron",
     ["Leonardo DiCaprio", "Kate Winslet", "Billy Zane",
      "Kathy Bates", "Bill Paxton"],
     "In 1912, on the maiden voyage of the RMS Titanic, a young woman engaged to a wealthy man falls in love with a "
     "poor artist who won his ticket in a card game — days before the ship strikes an iceberg."),
    ("La La Land", "la-la-land", 2016, "romance", "13+", "Damien Chazelle",
     ["Ryan Gosling", "Emma Stone", "John Legend",
      "Rosemarie DeWitt", "J. K. Simmons"],
     "In Los Angeles, an aspiring actress and a jazz pianist who dreams of opening his own club fall in love while "
     "chasing their ambitions — and discover what those dreams may cost them."),
    ("The Shining", "the-shining", 1980, "horror", "18+", "Stanley Kubrick",
     ["Jack Nicholson", "Shelley Duvall", "Danny Lloyd",
      "Scatman Crothers", "Barry Nelson"],
     "A writer takes a winter job as caretaker of the isolated Overlook Hotel and moves in with his wife and young son. "
     "As the snow cuts them off from the world, the hotel's dark past begins to take hold of him."),
    ("A Quiet Place", "a-quiet-place", 2018, "horror", "13+", "John Krasinski",
     ["Emily Blunt", "John Krasinski", "Millicent Simmonds",
      "Noah Jupe", "Cade Woodward"],
     "In a world overrun by creatures that hunt by sound, the Abbott family survives on a remote farm by living in "
     "near-total silence — a challenge that turns deadly with a new baby on the way."),
    ("The Godfather", "the-godfather", 1972, "drama", "18+", "Francis Ford Coppola",
     ["Marlon Brando", "Al Pacino", "James Caan",
      "Robert Duvall", "Diane Keaton"],
     "The ageing head of a New York crime family, Vito Corleone, must hand his empire to the next generation — and his "
     "reluctant youngest son, Michael, is drawn step by step into a world of power and violence."),
    ("The Grand Budapest Hotel", "the-grand-budapest-hotel", 2014, "comedy", "18+", "Wes Anderson",
     ["Ralph Fiennes", "Tony Revolori", "Saoirse Ronan",
      "Adrien Brody", "Willem Dafoe"],
     "Between the wars, in a fictional mountain republic in Europe, the legendary concierge of a grand hotel and his "
     "loyal lobby boy are caught up in the theft of a priceless painting and a fight over a family fortune."),
]

# Sample reviews written for the demo (no reviewer names): movie slug -> [(hours ago, score, text)]
FAMOUS_REVIEWS = {
    "inception": [(6, 5, "Every rewatch shows me something new. The hallway fight is incredible."),
                  (140, 4, "Complicated in the best way. The music stays with you.")],
    "interstellar": [(14, 5, "Huge, emotional and beautiful. The docking scene had me holding my breath."),
                     (210, 4, "Some of the science goes over my head, but the father–daughter story hits hard.")],
    "the-dark-knight": [(8, 5, "Heath Ledger's Joker is one of the best villains ever put on screen."),
                        (95, 5, "A superhero film that plays like a crime thriller. Still the best of its kind.")],
    "the-matrix": [(20, 5, "Changed action movies forever. The lobby scene still looks amazing."),
                   (260, 4, "Great ideas and style. It holds up well decades later.")],
    "mad-max-fury-road": [(11, 5, "Two hours of non-stop chase and it never gets boring."),
                          (180, 4, "Furiosa is the real hero of this film. Wild and beautiful.")],
    "gladiator": [(26, 5, "Epic in every sense. The ending gave me chills."),
                  (300, 4, "Russell Crowe is fantastic, and the score is unforgettable.")],
    "the-shawshank-redemption": [(4, 5, "A story about hope that never gets old. Perfect ending."),
                                 (130, 5, "Morgan Freeman's narration makes this film feel like a warm hug.")],
    "forrest-gump": [(35, 5, "Funny, sad and sweet all at once. Tom Hanks is wonderful."),
                     (220, 4, "A long journey through American history, told with a big heart.")],
    "titanic": [(16, 5, "I knew how it ends and I still cried."),
                (240, 4, "The last hour on the sinking ship is breathtaking filmmaking.")],
    "la-la-land": [(10, 4, "The colours, the music and that ending — bittersweet and lovely."),
                   (170, 5, "City of Stars has been stuck in my head for a week.")],
    "the-shining": [(30, 5, "Slow, cold and deeply unsettling. The hotel itself is the monster."),
                    (280, 4, "Not many jump scares, but the atmosphere stays with you.")],
    "a-quiet-place": [(7, 4, "The silence makes every small sound terrifying."),
                      (150, 5, "A horror film that is really about a family. Very tense.")],
    "the-godfather": [(48, 5, "A masterpiece. Every scene is perfectly made."),
                      (320, 5, "Al Pacino's transformation from start to end is incredible.")],
    "the-grand-budapest-hotel": [(22, 4, "Charming, funny and beautiful to look at in every frame."),
                                 (190, 5, "Ralph Fiennes is hilarious. Pure Wes Anderson magic.")],
}

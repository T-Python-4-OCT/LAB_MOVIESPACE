# Image credits

## What is where

- **Sample data (`core/seed_assets/`, loaded by `seed_hhmdb`)** — only free photos from
  [Pexels](https://www.pexels.com), used under the [Pexels license](https://www.pexels.com/license/).
  The 14 films use their real titles, years, directors and cast, but these images are **not** the official posters
  or stills: each is a Pexels photo chosen to match the film's mood, and the posters are unofficial covers composed
  for this project. Movie descriptions, biographies and reviews are short texts written for this demo.
- **Imported by the project owner (only in `db.sqlite3` and `media/`, loaded with `import_movie_images`)** —
  for a private class demo:
  - **Posters** of all 14 movies — official posters supplied by the project owner (screenshots), © their studios.
    The Shawshank Redemption poster had a screenshot overlay in one corner, which was cleaned up.
  - **Film stills** in the galleries of 10 films (A Quiet Place, Inception, La La Land, Mad Max: Fury Road,
    The Dark Knight, The Godfather, The Matrix, The Shawshank Redemption, The Shining, Titanic) — screenshots
    from movie-screencaps.com and images supplied by the project owner, © their studios.
  - **Photos of actors and directors** — mostly from Wikimedia Commons (via Wikipedia), each under the licence
    shown on its Commons page (mostly Creative Commons BY / BY-SA, some public domain); sources below.
    William Sadler, Cade Woodward, Lana Wachowski, Lilly Wachowski and the director photo of John Krasinski were
    supplied by the project owner (source not recorded). The Wachowskis' picture joins their two photos side by side.

  Don't publish `db.sqlite3` or `media/` with these images; `python manage.py seed_hhmdb --reset` returns to the
  Pexels-only data.

## Sample images in `core/seed_assets/` (Pexels — unofficial covers: poster photo + 8 gallery stills)

- **inception** — poster: https://www.pexels.com/photo/2170642/ · gallery: https://www.pexels.com/photo/2295433/, https://www.pexels.com/photo/2467163/, https://www.pexels.com/photo/2497641/, https://www.pexels.com/photo/1198828/, https://www.pexels.com/photo/96381/, https://www.pexels.com/photo/2425125/, https://www.pexels.com/photo/3249593/, https://www.pexels.com/photo/2944191/
- **interstellar** — poster: https://www.pexels.com/photo/33441885/ · gallery: https://www.pexels.com/photo/30495751/, https://www.pexels.com/photo/31585091/, https://www.pexels.com/photo/36633067/, https://www.pexels.com/photo/39483014/, https://www.pexels.com/photo/5258145/, https://www.pexels.com/photo/6138036/, https://www.pexels.com/photo/7170772/, https://www.pexels.com/photo/5255315/
- **the-dark-knight** — poster: https://www.pexels.com/photo/8624767/ · gallery: https://www.pexels.com/photo/11606537/, https://www.pexels.com/photo/12151765/, https://www.pexels.com/photo/14912754/, https://www.pexels.com/photo/15268068/, https://www.pexels.com/photo/35131834/, https://www.pexels.com/photo/9999925/, https://www.pexels.com/photo/8988969/, https://www.pexels.com/photo/28383007/
- **the-matrix** — poster: https://www.pexels.com/photo/36675526/ · gallery: https://www.pexels.com/photo/10493305/, https://www.pexels.com/photo/9854856/, https://www.pexels.com/photo/14938301/, https://www.pexels.com/photo/2352277/, https://www.pexels.com/photo/30226726/, https://www.pexels.com/photo/9814928/, https://www.pexels.com/photo/24880319/, https://www.pexels.com/photo/13740100/
- **mad-max-fury-road** — poster: https://www.pexels.com/photo/2808317/ · gallery: https://www.pexels.com/photo/2883597/, https://www.pexels.com/photo/2883604/, https://www.pexels.com/photo/2986355/, https://www.pexels.com/photo/3135927/, https://www.pexels.com/photo/3498367/, https://www.pexels.com/photo/3042633/, https://www.pexels.com/photo/14074979/, https://www.pexels.com/photo/5550905/
- **gladiator** — poster: https://www.pexels.com/photo/1809616/ · gallery: https://www.pexels.com/photo/2225440/, https://www.pexels.com/photo/2894487/, https://www.pexels.com/photo/532263/, https://www.pexels.com/photo/289831/, https://www.pexels.com/photo/226621/, https://www.pexels.com/photo/12312263/, https://www.pexels.com/photo/38409449/, https://www.pexels.com/photo/9349594/
- **the-shawshank-redemption** — poster: https://www.pexels.com/photo/2373897/ · gallery: https://www.pexels.com/photo/31809293/, https://www.pexels.com/photo/4977524/, https://www.pexels.com/photo/2817869/, https://www.pexels.com/photo/36600611/, https://www.pexels.com/photo/3379736/, https://www.pexels.com/photo/38457122/, https://www.pexels.com/photo/2590967/, https://www.pexels.com/photo/2575271/
- **forrest-gump** — poster: https://www.pexels.com/photo/2839447/ · gallery: https://www.pexels.com/photo/663437/, https://www.pexels.com/photo/36979596/, https://www.pexels.com/photo/37488657/, https://www.pexels.com/photo/6251663/, https://www.pexels.com/photo/3218718/, https://www.pexels.com/photo/18075874/, https://www.pexels.com/photo/11832789/, https://www.pexels.com/photo/1975106/
- **titanic** — poster: https://www.pexels.com/photo/11820070/ · gallery: https://www.pexels.com/photo/13008663/, https://www.pexels.com/photo/2852124/, https://www.pexels.com/photo/18358490/, https://www.pexels.com/photo/2575002/, https://www.pexels.com/photo/2575003/, https://www.pexels.com/photo/2899221/, https://www.pexels.com/photo/6615214/, https://www.pexels.com/photo/8318253/
- **la-la-land** — poster: https://www.pexels.com/photo/2990835/ · gallery: https://www.pexels.com/photo/16336232/, https://www.pexels.com/photo/1763068/, https://www.pexels.com/photo/2828634/, https://www.pexels.com/photo/3073891/, https://www.pexels.com/photo/3379257/, https://www.pexels.com/photo/736355/, https://www.pexels.com/photo/23848556/, https://www.pexels.com/photo/7234386/
- **the-shining** — poster: https://www.pexels.com/photo/15333022/ · gallery: https://www.pexels.com/photo/1855221/, https://www.pexels.com/photo/20763351/, https://www.pexels.com/photo/2384545/, https://www.pexels.com/photo/29055128/, https://www.pexels.com/photo/30262497/, https://www.pexels.com/photo/35476827/, https://www.pexels.com/photo/35636313/, https://www.pexels.com/photo/7688920/
- **a-quiet-place** — poster: https://www.pexels.com/photo/27949286/ · gallery: https://www.pexels.com/photo/10119143/, https://www.pexels.com/photo/11665148/, https://www.pexels.com/photo/13993619/, https://www.pexels.com/photo/14845826/, https://www.pexels.com/photo/29218798/, https://www.pexels.com/photo/3408552/, https://www.pexels.com/photo/5582808/, https://www.pexels.com/photo/6582560/
- **the-godfather** — poster: https://www.pexels.com/photo/2376780/ · gallery: https://www.pexels.com/photo/3441201/, https://www.pexels.com/photo/1845870/, https://www.pexels.com/photo/627681/, https://www.pexels.com/photo/1995538/, https://www.pexels.com/photo/2128334/, https://www.pexels.com/photo/33743142/, https://www.pexels.com/photo/38288317/, https://www.pexels.com/photo/39338174/
- **the-grand-budapest-hotel** — poster: https://www.pexels.com/photo/3120768/ · gallery: https://www.pexels.com/photo/1751633/, https://www.pexels.com/photo/2394983/, https://www.pexels.com/photo/3255668/, https://www.pexels.com/photo/3389616/, https://www.pexels.com/photo/352093/, https://www.pexels.com/photo/36694913/, https://www.pexels.com/photo/40729329/, https://www.pexels.com/photo/534124/

## Photos of actors and directors (Wikimedia Commons)

- Aaron Eckhart — https://thumb.wikimedia.org/wikipedia/commons/thumb/3/30/Aaron_Eckhart_%2829830286295%29_%28cropped%29.jpg/1280px-Aaron_Eckhart_%2829830286295%29_%28cropped%29.jpg
- Adrien Brody — https://thumb.wikimedia.org/wikipedia/commons/thumb/b/bd/AdrienBrody-byPhilipRomano.jpg/1280px-AdrienBrody-byPhilipRomano.jpg
- Al Pacino — https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/Al_Pacino_-_Killing_Castro_-_Q%26A_-_Tribeca_2026_-_by_%40JJxFile-23_%28cropped%29.jpg/1280px-Al_Pacino_-_Killing_Castro_-_Q%26A_-_Tribeca_2026_-_by_%40JJxFile-23_%28cropped%29.jpg
- Anne Hathaway — https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a5/AnneHathaway-byPhilipRomano-Crop.jpg/1280px-AnneHathaway-byPhilipRomano-Crop.jpg
- Barry Nelson — https://upload.wikimedia.org/wikipedia/commons/c/cc/Barry_Nelson_1962.jpg
- Bill Paxton — https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2f/Bill_Paxton_by_Gage_Skidmore.jpg/1280px-Bill_Paxton_by_Gage_Skidmore.jpg
- Billy Zane — https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8c/Billy_Zane_Photo_Op_GalaxyCon_Raleigh_2025_%28cropped%29.jpg/1280px-Billy_Zane_Photo_Op_GalaxyCon_Raleigh_2025_%28cropped%29.jpg
- Bob Gunton — https://upload.wikimedia.org/wikipedia/commons/7/74/Bob_Gunton%2C_1963_senior_photo.jpg
- Carrie-Anne Moss — https://thumb.wikimedia.org/wikipedia/commons/thumb/b/bd/Carrie-Anne_Moss_at_2026_Toronto_International_Film_Festival_-_%22YAGA%22_Premiere_14-2.jpg/1280px-Carrie-Anne_Moss_at_2026_Toronto_International_Film_Festival_-_%22YAGA%22_Premiere_14-2.jpg
- Charlize Theron — https://thumb.wikimedia.org/wikipedia/commons/thumb/7/73/CharlizeTheron-byPhilipRomano2.jpg/1280px-CharlizeTheron-byPhilipRomano2.jpg
- Christian Bale — https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0a/Christian_Bale-7837.jpg/1280px-Christian_Bale-7837.jpg
- Christopher Nolan — https://upload.wikimedia.org/wikipedia/commons/7/72/Christopher_Nolan_August_2026.jpg
- Clancy Brown — https://thumb.wikimedia.org/wikipedia/commons/thumb/7/76/Clancy_Brown_by_Gage_Skidmore_2.jpg/1280px-Clancy_Brown_by_Gage_Skidmore_2.jpg
- Connie Nielsen — https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2c/Connie_Nielsen_by_Gage_Skidmore.jpg/1280px-Connie_Nielsen_by_Gage_Skidmore.jpg
- Damien Chazelle — https://upload.wikimedia.org/wikipedia/commons/5/54/Damien_Chazelle_%28cropped%29.jpg
- Danny Lloyd — https://upload.wikimedia.org/wikipedia/commons/a/ac/Danny_Lloyd_Photo_Op_Nightmare_Weekend_Richmond_2023_%28cropped%29.jpg
- Diane Keaton — https://upload.wikimedia.org/wikipedia/commons/7/74/Diane_Keaton_2012-1_%28cropped%29_%28cropped%29.jpg
- Elliot Page — https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3b/ElliotPage-byPhilipRomano2.jpg/1280px-ElliotPage-byPhilipRomano2.jpg
- Emily Blunt — https://thumb.wikimedia.org/wikipedia/commons/thumb/4/45/Emily_Blunt_at_WWD_Style_Awards_2026-02.jpg/1280px-Emily_Blunt_at_WWD_Style_Awards_2026-02.jpg
- Emma Stone — https://thumb.wikimedia.org/wikipedia/commons/thumb/2/23/Emma_Stone_at_the_2025_Venice_Film_Festival-6313_%28cropped%29.jpg/1280px-Emma_Stone_at_the_2025_Venice_Film_Festival-6313_%28cropped%29.jpg
- Francis Ford Coppola — https://upload.wikimedia.org/wikipedia/commons/0/0b/Francis_Ford_Coppola_on_December_8%2C_2024_in_the_White_House_Oval_Office_%28cropped%29.jpg
- Frank Darabont — https://upload.wikimedia.org/wikipedia/commons/1/19/Frank_Darabont_at_the_PaleyFest_2011_-_The_Walking_Dead_panel.jpg
- Gary Oldman — https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e7/Gary_Oldman_%2813925515511%29_%28cropped%29.jpg/1280px-Gary_Oldman_%2813925515511%29_%28cropped%29.jpg
- Gary Sinise — https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2d/Gary_Sinise_2026_%28cropped%29.jpg/1280px-Gary_Sinise_2026_%28cropped%29.jpg
- George Miller — https://thumb.wikimedia.org/wikipedia/commons/thumb/1/13/George_Miller_%2835706244922%29.jpg/1280px-George_Miller_%2835706244922%29.jpg
- Heath Ledger — https://upload.wikimedia.org/wikipedia/commons/e/ea/Heath_Ledger_%282%29.jpg
- Hugh Keays-Byrne — https://thumb.wikimedia.org/wikipedia/commons/thumb/9/99/Hugh_Keays-Byrne_2019_%2832175116127%29_cropped.jpg/1280px-Hugh_Keays-Byrne_2019_%2832175116127%29_cropped.jpg
- Hugo Weaving — https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d1/Hugo_Weaving_2014.jpg/1280px-Hugo_Weaving_2014.jpg
- J. K. Simmons — https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/JK_Simmons_at_the_2024_Toronto_International_Film_Festival_%28cropped%29.jpg/1280px-JK_Simmons_at_the_2024_Toronto_International_Film_Festival_%28cropped%29.jpg
- Jack Nicholson — https://upload.wikimedia.org/wikipedia/commons/c/cf/Jack_Nicholson_2002.jpg
- James Caan — https://upload.wikimedia.org/wikipedia/en/8/85/James_Caan_-_1972.jpg
- James Cameron — https://upload.wikimedia.org/wikipedia/commons/4/4f/James_Cameron_at_53rd_Saturn_Awards_2026-01_%28cropped%29.jpg
- Jessica Chastain — https://thumb.wikimedia.org/wikipedia/commons/thumb/1/11/Jessica_Chastain-64631_%28cropped%29.jpg/1280px-Jessica_Chastain-64631_%28cropped%29.jpg
- Joaquin Phoenix — https://thumb.wikimedia.org/wikipedia/commons/thumb/d/dc/Joaquin_Phoenix-64908_%28cropped%29.jpg/1280px-Joaquin_Phoenix-64908_%28cropped%29.jpg
- Joe Pantoliano — https://upload.wikimedia.org/wikipedia/commons/b/b1/JoePantolianoFeb2009_%28cropped%29.jpg
- John Krasinski — https://upload.wikimedia.org/wikipedia/commons/e/ed/John_Krasinski_2022.jpg
- John Legend — https://thumb.wikimedia.org/wikipedia/commons/thumb/5/55/JohnLegend-byPhilipRomano.jpg/1280px-JohnLegend-byPhilipRomano.jpg
- Joseph Gordon-Levitt — https://thumb.wikimedia.org/wikipedia/commons/thumb/0/01/Joseph_Gordon_Levitt_Sundance_Film_Festival_2026_%28cropped%29.jpg/1280px-Joseph_Gordon_Levitt_Sundance_Film_Festival_2026_%28cropped%29.jpg
- Kate Winslet — https://upload.wikimedia.org/wikipedia/commons/5/53/KateWinslet_%28cropped%29.jpg
- Kathy Bates — https://upload.wikimedia.org/wikipedia/commons/1/1a/Kathy_Bates_by_Gage_Skidmore.jpg
- Keanu Reeves — https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b4/Keanu_Reeves_at_TIFF_2025_02_%28Cropped%29.jpg/1280px-Keanu_Reeves_at_TIFF_2025_02_%28Cropped%29.jpg
- Laurence Fishburne — https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c7/Laurence_Fishburne_at_53rd_Saturn_Awards_2026.jpg/1280px-Laurence_Fishburne_at_53rd_Saturn_Awards_2026.jpg
- Leonardo DiCaprio — https://upload.wikimedia.org/wikipedia/commons/2/2d/LeoPTABFI191125-28_%28cropped%29.jpg
- Mackenzie Foy — https://upload.wikimedia.org/wikipedia/commons/2/2c/Mackenzie_Foy_Cannes_2015.jpg
- Marion Cotillard — https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8e/Marion_Cotillard-1061.jpg/1280px-Marion_Cotillard-1061.jpg
- Marlon Brando — https://upload.wikimedia.org/wikipedia/commons/5/53/Marlon_Brando_publicity_for_One-Eyed_Jacks.png
- Matthew McConaughey — https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0d/Matthew_McConaughey_at_the_2025_Toronto_Film_Festival_%283x4_cropped%29.jpg/1280px-Matthew_McConaughey_at_the_2025_Toronto_Film_Festival_%283x4_cropped%29.jpg
- Michael Caine — https://thumb.wikimedia.org/wikipedia/commons/thumb/6/66/Michael_Caine_1967_further_crop.tif/lossless-page1-1280px-Michael_Caine_1967_further_crop.tif.png
- Millicent Simmonds — https://upload.wikimedia.org/wikipedia/commons/1/15/Millicent_simmonds_2021_1.jpg
- Morgan Freeman — https://thumb.wikimedia.org/wikipedia/commons/thumb/4/42/Morgan_Freeman_at_The_Pentagon_on_2_August_2023_-_230802-D-PM193-3363_%28cropped%29.jpg/1280px-Morgan_Freeman_at_The_Pentagon_on_2_August_2023_-_230802-D-PM193-3363_%28cropped%29.jpg
- Mykelti Williamson — https://thumb.wikimedia.org/wikipedia/commons/thumb/6/61/Mykelti_Williamson_%2831627443022%29.jpg/1280px-Mykelti_Williamson_%2831627443022%29.jpg
- Nicholas Hoult — https://thumb.wikimedia.org/wikipedia/commons/thumb/0/08/Nicholas_Hoult-67849_%28cropped%29.jpg/1280px-Nicholas_Hoult-67849_%28cropped%29.jpg
- Noah Jupe — https://thumb.wikimedia.org/wikipedia/commons/thumb/4/41/Noah_Jupe_at_the_2025_Toronto_International_Film_Festival_%28cropped%29.jpg/1280px-Noah_Jupe_at_the_2025_Toronto_International_Film_Festival_%28cropped%29.jpg
- Oliver Reed — https://thumb.wikimedia.org/wikipedia/commons/thumb/0/05/Oliver_Reed_1968_recropped.jpg/1280px-Oliver_Reed_1968_recropped.jpg
- Ralph Fiennes — https://thumb.wikimedia.org/wikipedia/commons/thumb/2/23/ConclaveBFILFF101024_%2816_of_44%29_%2854062064271%29_%28cropped%29.jpg/1280px-ConclaveBFILFF101024_%2816_of_44%29_%2854062064271%29_%28cropped%29.jpg
- Richard Harris — https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9d/Richard_Harris_1985_%281%29.jpg/1280px-Richard_Harris_1985_%281%29.jpg
- Ridley Scott — https://upload.wikimedia.org/wikipedia/commons/b/b5/Ridley_Scott_At_BFI_-_BFI_Southbank_-_Saturday_4th_October_2025_%28cropped%29.jpg
- Robert Duvall — https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f9/Robert_Duvall_%28actor%2C_at_home%2C_New_York_City_apartment%2C_1984%29_%28cropped%29.jpg/1280px-Robert_Duvall_%28actor%2C_at_home%2C_New_York_City_apartment%2C_1984%29_%28cropped%29.jpg
- Robert Zemeckis — https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d7/Robert_Zemeckis_%22The_Walk%22_at_Opening_Ceremony_of_the_28th_Tokyo_International_Film_Festival_%2821835891403%29_%28cropped%29.jpg/1280px-Robert_Zemeckis_%22The_Walk%22_at_Opening_Ceremony_of_the_28th_Tokyo_International_Film_Festival_%2821835891403%29_%28cropped%29.jpg
- Robin Wright — https://upload.wikimedia.org/wikipedia/commons/c/cd/Robin_Wright_Cannes_2017.jpg
- Rosemarie DeWitt — https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a4/Rosemarie_Dewitt_at_the_2026_Cannes_Film_Festival_%28cropped%29.jpg/1280px-Rosemarie_Dewitt_at_the_2026_Cannes_Film_Festival_%28cropped%29.jpg
- Russell Crowe — https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fa/Russell_Crowe_Venice_2026.jpg/1280px-Russell_Crowe_Venice_2026.jpg
- Ryan Gosling — https://thumb.wikimedia.org/wikipedia/commons/thumb/0/08/GoslingBFI081223_%2810_of_30%29_%2853389077811%29_%28cropped%29.jpg/1280px-GoslingBFI081223_%2810_of_30%29_%2853389077811%29_%28cropped%29.jpg
- Sally Field — https://thumb.wikimedia.org/wikipedia/commons/thumb/6/62/Sally_Field_-_Grauman%27s_Egyptian_Theatre_-_Norma_Rae.jpg/1280px-Sally_Field_-_Grauman%27s_Egyptian_Theatre_-_Norma_Rae.jpg
- Saoirse Ronan — https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ae/MKr349648_Saoirse_Ronan_%28The_Outrun%2C_Berlinale_2024%29.jpg/1280px-MKr349648_Saoirse_Ronan_%28The_Outrun%2C_Berlinale_2024%29.jpg
- Scatman Crothers — https://upload.wikimedia.org/wikipedia/commons/c/c3/Scatman_Crothers_-_Southern_Campus_1960_crop.jpg
- Shelley Duvall — https://upload.wikimedia.org/wikipedia/commons/2/2c/Shelley_Duvall_Bernice_Bobs_Her_Hair_1977.JPG
- Stanley Kubrick — https://upload.wikimedia.org/wikipedia/commons/5/59/Stanley_Kubrick_in_Dr._Strangelove_Trailer_%284%29_Cropped.jpg
- Tim Robbins — https://thumb.wikimedia.org/wikipedia/commons/thumb/6/61/Tim_Robbins_%28Berlin_Film_Festival_2013%29.jpg/1280px-Tim_Robbins_%28Berlin_Film_Festival_2013%29.jpg
- Tom Hanks — https://upload.wikimedia.org/wikipedia/commons/3/39/TomHanksPrincEdw031223_%2811_of_41%29_%28cropped%29.jpg
- Tom Hardy — https://upload.wikimedia.org/wikipedia/commons/1/14/Tom_Hardy_by_Gage_Skidmore_in_2018.jpg
- Tony Revolori — https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ec/Tony_Revolori_by_Gage_Skidmore.jpg/1280px-Tony_Revolori_by_Gage_Skidmore.jpg
- Wes Anderson — https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5e/Wes_Anderson-7541_%28cropped%29.jpg/1280px-Wes_Anderson-7541_%28cropped%29.jpg
- Willem Dafoe — https://upload.wikimedia.org/wikipedia/commons/1/12/Willem_Dafoe_at_78th_Locarno_Film_Festival_%28cropped%29.jpg
- Zoë Kravitz — https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a5/Zoe_Kravitz_at_Caught_stealing_premiere_London_2025.jpg/1280px-Zoe_Kravitz_at_Caught_stealing_premiere_London_2025.jpg

## Fonts and libraries (in `static/`)

- Roboto — Google Fonts, SIL Open Font License 1.1 (`static/fonts/Roboto-latin.woff2`).
- Swiper 11.1.14 — MIT License, © Vladimir Kharlampidi (`static/vendor/swiper/`).
- GLightbox 3.3.0 — MIT License, © Biati Digital (`static/vendor/glightbox/`).

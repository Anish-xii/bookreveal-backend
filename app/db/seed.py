# app/db/seed.py
import os
from datetime import datetime
from dotenv import load_dotenv

from app.db.database import SessionLocal, engine, Base
from app.db.models import Book, Author, Genre, User, UserRole
from app.core.security import get_password_hash

load_dotenv()


def seed_database():
    print("Dropping all existing tables...")
    Base.metadata.drop_all(bind=engine)

    print("Recreating clean tables...")
    Base.metadata.create_all(bind=engine)

    print("Starting database seed...")
    db = SessionLocal()

    try:
        # 1. SEED GENRES (1-indexed order matches associations below)
        print("Injecting Genres...")
        genres_data = [
            "Self-Help", "Business", "Finance", "Philosophy", "Psychology",
            "History", "Fantasy", "Magic", "Light Novel", "Isekai",
            "Horror", "Thriller", "Classic", "Adventure", "Anthropology",
            "Behavioral economics", "Cognitive science", "Fiction", "Investing",
            "Nonfiction", "Personal development", "Productivity", "Social science",
            "Strategy", "Suspense", "1-example-g", "2-example-g", "3-example-g"
        ]

        db_genres = {}
        for idx, name in enumerate(genres_data, start=1):
            genre = Genre(name=name)
            db.add(genre)
            db_genres[idx] = genre

        db.flush()

        # 2. SEED AUTHORS (1-indexed order matches associations below)
        print("Injecting Authors...")
        authors_data = [
            {
                "name": "Robert Greene",
                "bio": "Robert Greene is an American author renowned for his books on strategy, power, and human behavior. Drawing on history, philosophy, and psychology, he analyzes the mechanisms of influence, manipulation, and social dynamics. Greene’s work is notable for blending practical advice with historical examples from figures such as Machiavelli, Sun Tzu, and historical rulers. His most famous book, The 48 Laws of Power, explores strategies for gaining and maintaining power, achieving worldwide popularity among business leaders, artists, and strategists. Other works, including The Art of Seduction, Mastery, and The Laws of Human Nature, further examine personal development, leadership, and interpersonal dynamics. Greene’s books are widely regarded for their candid, sometimes controversial insights into ambition, influence, and human behavior, making him a key figure in modern self-help and strategy literature.",
                "dob": "1959-05-14"
            },
            {
                "name": "Robert Kiyosaki",
                "bio": "Robert Kiyosaki is an American entrepreneur, investor, and personal finance educator best known for his work on financial literacy and wealth-building strategies. He gained global recognition with his bestselling book Rich Dad Poor Dad, which contrasts the financial philosophies of his “rich dad” and “poor dad” and emphasizes the importance of financial education, investing, and entrepreneurship over traditional employment. Kiyosaki has authored numerous follow-up books, created educational games like Cashflow, and founded Rich Global LLC, focusing on teaching financial skills. His teachings promote understanding assets versus liabilities, passive income, and leveraging investments to achieve financial independence. While influential, his work has also attracted criticism for anecdotal content and high-risk investment advice, yet he remains a prominent figure in popular personal finance and entrepreneurial education worldwide.",
                "dob": "1947-04-08"
            },
            {
                "name": "Niccolò Machiavelli",
                "bio": "Niccolò Machiavelli was an Italian diplomat, political philosopher, and writer of the Renaissance period. Born in Florence in 1469, he served as a senior official in the Florentine Republic, undertaking diplomatic missions across Europe. After the powerful Medici family returned to power in 1512, he was dismissed, imprisoned, and later exiled from political life. During his exile, he wrote his most famous work, The Prince, a short treatise offering pragmatic advice to rulers on acquiring and maintaining power. The book’s candid discussion of political manipulation and realism gave rise to the term “Machiavellian.” Though often associated with cynicism, his broader writings, including Discourses on Livy, reveal a deep interest in republican government and civic virtue, securing his lasting influence on modern political thought.",
                "dob": "1469-05-03"
            },
            {
                "name": "James Clear",
                "bio": "James Clear is an American author, entrepreneur, and speaker best known for his work on habits, decision-making, and continuous improvement. He gained international recognition with his bestselling book Atomic Habits, which presents a practical framework for building good habits and breaking bad ones through small, consistent changes. The book emphasizes the power of systems over goals and highlights how tiny behavioral adjustments can compound into significant long-term results. Clear began writing about self-improvement after recovering from a serious sports injury in college, an experience that shaped his interest in incremental progress. His weekly newsletter and articles reach millions of readers worldwide, translating research from psychology, neuroscience, and behavioral economics into accessible strategies. His work has influenced individuals, teams, and organizations seeking sustainable personal and professional growth.",
                "dob": "1986-01-22"
            },
            {
                "name": "Daniel Kahneman",
                "bio": "Daniel Kahneman was an Israeli-American psychologist whose groundbreaking work transformed economics and decision science. Born in Tel Aviv in 1934 and raised partly in France during World War II, he later studied psychology and mathematics at the Hebrew University of Jerusalem and earned his PhD from the University of California, Berkeley. Kahneman is best known for his collaboration with Amos Tversky, with whom he developed prospect theory—a model describing how people actually make decisions under risk, often deviating from rational economic assumptions. Their research revealed common cognitive biases and heuristics that shape human judgment. In 2002, Kahneman received the Nobel Memorial Prize in Economic Sciences for integrating psychological insights into economic theory. His influential book, Thinking, Fast and Slow, brought his ideas to a global audience, exploring the dual systems that guide human thought.",
                "dob": "1934-03-05"
            },
            {
                "name": "Yuval Noah Harari",
                "bio": "Yuval Noah Harari is an Israeli historian and professor at the Hebrew University of Jerusalem, widely recognized for his works on human history, society, and the future of humanity. He gained international acclaim with Sapiens: A Brief History of Humankind, which traces the development of Homo sapiens from prehistoric times to the modern era, exploring how cognitive, agricultural, and scientific revolutions shaped societies. Harari continued his exploration of humanity with Homo Deus, examining possible futures shaped by technology, artificial intelligence, and biotechnology, and 21 Lessons for the 21st Century, which addresses contemporary social and political challenges. His writing is known for synthesizing complex historical, scientific, and philosophical ideas into accessible narratives, provoking global discussion about ethics, progress, and the long-term trajectory of human civilization.",
                "dob": "1976-02-24"
            },
            {
                "name": "J.K. Rowling",
                "bio": "J.K. Rowling is a British author best known for creating the Harry Potter series, one of the most successful literary franchises in history. Born in 1965 in Yate, England, she studied at the University of Exeter before working in various jobs, including as a researcher and bilingual secretary. The idea for Harry Potter reportedly came to her during a train journey in 1990. The first book, Harry Potter and the Philosopher's Stone, was published in 1997 and became an international sensation, spawning six sequels, a major film series, and a vast global fan base. Rowling later expanded the wizarding world with companion works and screenplays, including the Fantastic Beasts films. Beyond fantasy, she has written crime fiction under the pseudonym Robert Galbraith. Her career has been marked by both extraordinary literary success and public controversy.",
                "dob": "1965-07-31"
            },
            {
                "name": "L. Frank Baum",
                "bio": "L. Frank Baum was an American author best known for writing children’s fantasy literature, particularly the Oz series. Born in 1856 in Chittenango, New York, he worked in a variety of professions—including journalism, acting, and store management—before achieving literary success. His storytelling combined imaginative fantasy with distinctly American settings and characters. His most famous work, The Wonderful Wizard of Oz, was published in 1900 and became an instant success. The story of Dorothy’s journey through the magical Land of Oz captivated readers and led Baum to write thirteen additional Oz books. Baum’s vivid world-building, memorable characters, and blend of adventure and moral lessons helped shape early American fantasy literature, leaving a lasting cultural legacy that continues through adaptations and reinterpretations.",
                "dob": "1856-05-15"
            },
            {
                "name": "J.R.R. Tolkien",
                "bio": "J.R.R. Tolkien was an English writer, philologist, and academic best known for creating the richly imagined world of Middle-earth. Born in 1892 in Bloemfontein, South Africa, and raised in England, he later became a professor of Anglo-Saxon at the University of Oxford. His scholarly expertise in language and medieval literature deeply influenced his fiction, especially his creation of fully developed invented languages. Tolkien first gained wide recognition with The Hobbit, a children’s fantasy novel introducing readers to Middle-earth. He expanded this world in his epic trilogy, The Lord of the Rings, published between 1954 and 1955. The series became a cornerstone of modern fantasy literature. Through his detailed mythology, complex characters, and themes of heroism and friendship, Tolkien profoundly shaped the fantasy genre and inspired generations of writers and readers worldwide.",
                "dob": "1892-01-03"
            },
            {
                "name": "Reki Kawahara",
                "bio": "Reki Kawahara is a Japanese author best known for his influential contributions to the isekai and virtual reality genres in light novels. He gained fame with Sword Art Online, which debuted online in 2002 and was later published in print. The series explores the experiences of players trapped in virtual reality MMORPGs, combining action, romance, and psychological tension. Kawahara also created Accel World, another popular series that focuses on augmented reality and personal growth through competitive gaming. His works are celebrated for immersive world-building, compelling characters, and reflections on technology’s impact on society. Several of his novels have been adapted into successful anime, manga, and games, making him a key figure in modern Japanese pop culture and global interest in light novel storytelling.",
                "dob": "1974-08-17"
            },
            {
                "name": "Tappei Nagatsuki",
                "bio": "Tappei Nagatsuki is a Japanese author best known for his work in the isekai and fantasy genres. He gained prominence with the light novel series Re:Zero − Starting Life in Another World, which began as a web novel in 2012 before being officially published. The story follows Subaru Natsuki, a young man transported to a fantasy world, who discovers he has the power to return from death and alter events, blending psychological tension, dark fantasy, and complex character development. Nagatsuki’s storytelling is noted for its intricate plot twists, emotional depth, and exploration of human resilience in the face of despair. The series’ success led to manga adaptations, an anime television series, and video games, earning him a significant following in Japan and internationally and solidifying his role as a key figure in modern light novel literature.",
                "dob": "1987-03-11"
            },
            {
                "name": "Kugane Maruyama",
                "bio": "Kugane Maruyama is a Japanese author best known for creating the dark fantasy light novel series Overlord. He began the story as a web novel in 2010 before it was acquired for print publication, with illustrations by so-bin. The series quickly gained popularity for its unique premise and morally complex protagonist. Overlord follows a salaryman who becomes trapped inside a virtual reality game as his powerful skeletal avatar, Momonga (later known as Ainz Ooal Gown). Unlike many isekai stories that focus on heroic journeys, Maruyama’s work explores themes of power, strategy, and ethical ambiguity from the perspective of an overwhelmingly dominant ruler. The franchise has expanded into manga adaptations, anime seasons, and films, earning international recognition and becoming a major title within the modern isekai genre.",
                "dob": "1979-01-01"
            },
            {
                "name": "Fuse",
                "bio": "Fuse is a Japanese light novel author best known for creating the fantasy series That Time I Got Reincarnated as a Slime. He originally began the story as a web novel on the user-generated fiction site Shōsetsuka ni Narō in 2013. Its popularity led to a light novel publication deal, illustrated by Mitz Vah, and later to a highly successful manga adaptation and anime series. The franchise follows an ordinary man who is reincarnated in a fantasy world as a slime monster named Rimuru Tempest. The series stands out in the isekai genre for its focus on world-building, diplomacy, and community-building alongside action and adventure. Fuse’s work has become a major success both in Japan and internationally, contributing significantly to the global popularity of modern isekai storytelling.",
                "dob": "1980-01-01"
            },
            {
                "name": "Stephen King",
                "bio": "Stephen King is an American writer widely regarded as the master of horror, supernatural fiction, suspense, and fantasy. Born in Portland, Maine, in 1947, he began writing at an early age, publishing short stories in magazines while working as a teacher. King’s works are known for their vivid characterization, compelling narratives, and exploration of human fears and societal anxieties. He achieved fame with Carrie, his first published novel, and continued to produce iconic works including The Shining, It, and Misery. Many of his novels and stories have been adapted into successful films, television series, and miniseries, cementing his influence on both literature and popular culture. King’s prolific career spans decades, and his contributions have shaped modern horror, blending psychological depth with supernatural elements to captivate readers worldwide.",
                "dob": "1947-09-21"
            },
            {
                "name": "Bram Stoker",
                "bio": "Bram Stoker was an Irish writer best known for his classic Gothic horror novel Dracula (1897), a work that profoundly shaped the modern image of the vampire. Born in Dublin in 1847, Stoker suffered from illness during his childhood, spending long periods bedridden—an experience that may have influenced his fascination with the macabre and supernatural. He studied mathematics at Trinity College Dublin and later worked as a civil servant before becoming the personal assistant to actor Henry Irving and manager of the Lyceum Theatre in London. Although Stoker wrote several novels, short stories, and works of nonfiction, Dracula remains his most celebrated achievement, inspiring countless adaptations in literature, film, and popular culture. His blend of folklore, suspense, and psychological tension secured his lasting legacy in horror fiction.",
                "dob": "1847-11-08"
            },
            {
                "name": "1-example-Author",
                "bio": "This is a dummy author used for testing purposes. It does not represent a real person and is only intended to provide data for development and testing of the application.",
                "dob": "1950-01-01"
            },
            {
                "name": "2-example-Author",
                "bio": "This is another dummy author used for testing purposes. It serves to populate the database with sample data and does not correspond to an actual individual.",
                "dob": "1960-01-01"
            },
            {
                "name": "3-example-Author",
                "bio": "This is a third dummy author used for testing purposes. It serves to populate the database with sample data and does not correspond to an actual individual.",
                "dob": "1970-01-01"
            }
        ]

        db_authors = {}
        for idx, a in enumerate(authors_data, start=1):
            author = Author(
                name=a["name"],
                bio=a["bio"],
                dob=datetime.strptime(a["dob"], "%Y-%m-%d").date()
            )
            db.add(author)
            db_authors[idx] = author

        db.flush()

        # 3. SEED BOOKS & ASSOCIATIONS
        print("Injecting Books and linking Authors & Genres...")
        books_data = [
            # Robert Greene (1-3)
            {
                "title": "The 48 Laws of Power",
                "pages": 452,
                "publishedDate": "1998-09-01",
                "description": "The 48 Laws of Power is a bestselling guide on strategy, influence, and social dynamics written by Robert Greene. Drawing on historical examples from figures such as Machiavelli, Sun Tzu, and powerful rulers throughout history, the book outlines 48 principles designed to help readers acquire, maintain, and defend power in personal and professional settings. Each “law” combines practical advice with historical anecdotes, offering lessons on manipulation, leadership, and negotiation. While praised for its insight into human behavior, the book has also been criticized for promoting ruthless or morally ambiguous tactics. Despite this, it has achieved global popularity, influencing business leaders, artists, and strategists, and has become a reference point in discussions about power, ambition, and strategy in modern culture.",
                "coverImage": "https://m.media-amazon.com/images/I/71aG+xDKSYL.jpg",
                "authorIds": [1],
                "genreIds": [1, 2, 4, 24]
            },
            {
                "title": "Mastery",
                "pages": 352,
                "publishedDate": "2012-11-13",
                "description": "Mastery is a book by Robert Greene that explores the path to achieving excellence in any field. Building on historical and contemporary examples, Greene examines the lives of renowned figures such as Leonardo da Vinci, Albert Einstein, and modern innovators, distilling their approaches into strategies for skill development, creativity, and lifelong learning. The book emphasizes the importance of deliberate practice, mentorship, and understanding one’s unique strengths to reach mastery. Unlike his other works focused on power or strategy, Mastery centers on personal growth, patience, and the long-term cultivation of expertise. It has been widely regarded as a motivational guide for aspiring professionals, creatives, and anyone seeking to refine their craft and realize their full potential.",
                "coverImage": "https://encrypted-tbn1.gstatic.com/shopping?q=tbn:ANd9GcTuOg_Nid4Awm3MnffQbIFwZRGTBXrxr8yTIsp0CvfcnscKmpC82zYN_5CB-LFp9N_rgMhpCuAg&usqp=CAc",
                "authorIds": [1],
                "genreIds": [1, 2, 5, 21]
            },
            {
                "title": "The Laws of Human Nature",
                "pages": 624,
                "publishedDate": "2018-10-23",
                "description": "The Laws of Human Nature is a comprehensive exploration of human behavior written by Robert Greene. The book examines the psychological drives, biases, and instincts that shape how people think, feel, and act, offering strategies to understand and influence others while mastering oneself. Greene draws on history, philosophy, and contemporary examples to illustrate universal patterns of human nature, including ambition, envy, conformity, and aggression. Each chapter presents practical insights into recognizing these tendencies in everyday life, from personal relationships to professional settings. Praised for its depth and applicability, The Laws of Human Nature combines psychological analysis with actionable guidance, making it a key resource for readers seeking self-awareness, social intelligence, and a nuanced understanding of human behavior.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1620206225i/39330937.jpg",
                "authorIds": [1],
                "genreIds": [1, 4, 5, 21]
            },
            # Robert Kiyosaki (4-5)
            {
                "title": "Rich Dad Poor Dad",
                "pages": 336,
                "publishedDate": "1997-04-01",
                "description": "Rich Dad Poor Dad is a bestselling personal finance book by Robert Kiyosaki that emphasizes financial literacy, investing, and entrepreneurship. The book contrasts the lessons Kiyosaki learned from his “poor dad” (his biological father) and his “rich dad” (his friend’s father), highlighting the differences in mindset about money, work, and wealth-building. Through anecdotes and practical advice, the book teaches concepts such as distinguishing assets from liabilities, generating passive income, and leveraging investments to achieve financial independence. Its accessible style and motivational message have made it influential worldwide, inspiring readers to rethink conventional approaches to money, pursue financial education, and adopt a more proactive approach to wealth creation.",
                "coverImage": "https://m.media-amazon.com/images/I/81bsw6fnUiL.jpg",
                "authorIds": [2],
                "genreIds": [1, 2, 3, 21]
            },
            {
                "title": "Cashflow Quadrant",
                "pages": 352,
                "publishedDate": "1998-01-01",
                "description": "Cashflow Quadrant is a financial education book by Robert Kiyosaki that builds on the principles introduced in Rich Dad Poor Dad. It presents a framework for understanding how people earn income, dividing earners into four categories: Employee, Self-Employed, Business Owner, and Investor. The book emphasizes the importance of moving from active income (Employee and Self-Employed) to passive and leveraged income (Business Owner and Investor) to achieve financial freedom. Kiyosaki provides practical advice on mindset, investing, entrepreneurship, and wealth-building strategies, encouraging readers to focus on financial education and long-term planning. Cashflow Quadrant has become a widely cited resource in personal finance, helping individuals understand different approaches to income generation and the steps needed to gain financial independence.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1483023081i/81922.jpg",
                "authorIds": [2],
                "genreIds": [1, 2, 3, 19]
            },
            # Well-Known (6-9)
            {
                "title": "The Prince",
                "pages": 140,
                "publishedDate": "1532-01-01",
                "description": "The Prince is a seminal work of political philosophy by Niccolò Machiavelli, written during his exile from Florence. The book offers practical advice to rulers and aspiring leaders on acquiring, consolidating, and maintaining political power, often emphasizing pragmatism over morality. Machiavelli draws on historical examples of rulers, city-states, and military leaders to illustrate strategies for governance, manipulation, and diplomacy. Famous for its candid approach, The Prince explores themes such as the use of fear versus love, the importance of adaptability, and the necessity of appearing virtuous while acting strategically. Though controversial for its perceived cynicism, the book profoundly influenced political thought and realism, making it a cornerstone text in understanding leadership, statecraft, and the mechanics of power throughout history.",
                "coverImage": "https://m.media-amazon.com/images/I/51KV9QHeUBL.jpg",
                "authorIds": [3],
                "genreIds": [4, 5, 6, 13, 24]
            },
            {
                "title": "Atomic Habits",
                "pages": 320,
                "publishedDate": "2018-10-16",
                "description": "Atomic Habits is a bestselling book by James Clear that focuses on building good habits, breaking bad ones, and creating lasting personal change through small, incremental actions. Clear emphasizes the power of tiny improvements, showing how small behavioral adjustments can compound over time to produce significant results. The book presents a practical framework based on four key principles: making habits obvious, attractive, easy, and satisfying. It combines insights from psychology, neuroscience, and behavioral economics with actionable strategies, real-world examples, and clear explanations. Atomic Habits has been widely praised for its accessibility and effectiveness, becoming a major influence in personal development and productivity, helping readers develop systems that foster consistent growth and long-term success.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1655988385i/40121378.jpg",
                "authorIds": [4],
                "genreIds": [1, 5, 21, 22]
            },
            {
                "title": "Thinking, Fast and Slow",
                "pages": 499,
                "publishedDate": "2011-10-25",
                "description": "Thinking, Fast and Slow is a groundbreaking work by Daniel Kahneman that explores the dual processes of human thought. The book distinguishes between two systems: System 1, which is fast, intuitive, and automatic, and System 2, which is slow, deliberate, and analytical. Kahneman examines how these systems interact to influence judgment, decision-making, and problem-solving, revealing common cognitive biases and heuristics that lead people to make errors even in seemingly rational situations. Drawing on decades of research in psychology and behavioral economics, the book provides insights into risk, probability, and human behavior. Widely acclaimed for its clarity and depth, Thinking, Fast and Slow has become a foundational text for understanding the mechanics of thought, influencing fields ranging from economics to management, education, and personal decision-making.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1317793965i/11468377.jpg",
                "authorIds": [5],
                "genreIds": [5, 17, 16, 20]
            },
            {
                "title": "Sapiens: A Brief History of Humankind",
                "pages": 464,
                "publishedDate": "2011-01-01",
                "description": "Sapiens: A Brief History of Humankind is a bestselling work by Yuval Noah Harari that explores the history of Homo sapiens from the emergence of our species to the present day. The book examines key revolutions in human development, including the cognitive, agricultural, and scientific revolutions, and how these shaped societies, economies, and cultures. Harari combines anthropology, history, and biology to explain how humans came to dominate the planet, exploring concepts such as social structures, religion, trade, and technological innovation. His narrative highlights both the achievements and the unintended consequences of human progress, offering a broad perspective on how culture, cooperation, and imagination have driven civilization. Sapiens has been praised for its engaging storytelling and accessibility, becoming an international phenomenon and sparking discussion about humanity’s past, present, and future.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1703329310i/23692271.jpg",
                "authorIds": [6],
                "genreIds": [6, 20, 15, 23]
            },
            # Magical (10-12)
            {
                "title": "Harry Potter and the Sorcerer's Stone",
                "pages": 309,
                "publishedDate": "1997-06-26",
                "description": "Harry Potter and the Sorcerer's Stone is the first book in J.K. Rowling’s globally acclaimed Harry Potter series. The novel introduces Harry Potter, a young orphan who discovers on his eleventh birthday that he is a wizard and has been accepted to Hogwarts School of Witchcraft and Wizardry. The story follows Harry as he navigates the magical world, makes friends like Hermione Granger and Ron Weasley, and uncovers the mystery of the Sorcerer’s Stone, an object that grants immortality and unlimited wealth. Themes of friendship, courage, and the battle between good and evil are central to the narrative. Published in 1997, the book launched a worldwide phenomenon, spawning sequels, films, merchandise, and a devoted fanbase, establishing Rowling as one of the most influential authors in modern children’s literature.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1474154022i/3.jpg",
                "authorIds": [7],
                "genreIds": [7, 8, 14, 18]
            },
            {
                "title": "The Wonderful Wizard of Oz",
                "pages": 275,
                "publishedDate": "1900-05-17",
                "description": "The Wonderful Wizard of Oz is a classic children’s fantasy novel by L. Frank Baum. It tells the story of Dorothy, a young girl from Kansas who is swept away by a cyclone to the magical Land of Oz. Alongside her companions—the Scarecrow, the Tin Woodman, and the Cowardly Lion—she embarks on a journey to see the Wizard of Oz, hoping he can help her return home. The novel explores themes of friendship, courage, and self-discovery, featuring imaginative settings, memorable characters, and whimsical adventures. Its popularity led Baum to write thirteen additional Oz books, creating one of the most enduring fantasy series in American literature. The Wonderful Wizard of Oz has inspired countless adaptations in stage, film, and other media, cementing its status as a cultural and literary classic.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1398003737i/236093.jpg",
                "authorIds": [8],
                "genreIds": [7, 8, 13, 14, 18]
            },
            {
                "title": "The Fellowship of the Ring",
                "pages": 423,
                "publishedDate": "1954-07-29",
                "description": "The Fellowship of the Ring is the first volume of J.R.R. Tolkien’s epic The Lord of the Rings trilogy. The story follows Frodo Baggins, a hobbit entrusted with the task of destroying the One Ring, a powerful artifact created by the Dark Lord Sauron, to prevent him from conquering Middle-earth. Frodo is joined by the Fellowship—a diverse group including hobbits, humans, an elf, a dwarf, and a wizard—on a perilous journey across mountains, forests, and dark lands. Themes of friendship, courage, and the struggle between good and evil are central to the narrative, alongside Tolkien’s signature world-building and rich mythological detail. Published in 1954, The Fellowship of the Ring helped establish modern high fantasy, inspiring generations of readers, writers, and adaptations in film, radio, and games.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1654215925i/61215351.jpg",
                "authorIds": [9],
                "genreIds": [7, 8, 13, 14, 18]
            },
            # Anime Light Novels (13-16)
            {
                "title": "Sword Art Online 1: Aincrad",
                "pages": 256,
                "publishedDate": "2009-04-10",
                "description": "Sword Art Online 1: Aincrad is the first volume of Reki Kawahara’s popular Sword Art Online light novel series. The story follows Kirito, a skilled gamer trapped in the virtual reality MMORPG Sword Art Online, where dying in the game means dying in real life. He must navigate the dangerous floating castle of Aincrad, level by level, to survive and free himself and other players. The novel combines action, adventure, and romance while exploring themes of identity, resilience, and the psychological effects of immersive virtual worlds. Its fast-paced storytelling, immersive world-building, and compelling characters helped establish the series as a cornerstone of modern isekai and virtual reality-themed fiction. Aincrad’s success led to anime, manga, and video game adaptations, making it a defining title in Japanese pop culture.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1393218012i/18513556.jpg",
                "authorIds": [10],
                "genreIds": [7, 9, 14, 18]
            },
            {
                "title": "Re:Zero, Vol. 1",
                "pages": 240,
                "publishedDate": "2014-01-24",
                "description": "Re:Zero, Vol. 1 is the first volume of Tappei Nagatsuki’s acclaimed Re:Zero − Starting Life in Another World light novel series. The story introduces Subaru Natsuki, an ordinary young man who is suddenly transported to a fantasy world. He quickly discovers he possesses a mysterious ability: whenever he dies, he returns to a specific point in the past, giving him the chance to alter events and survive. This volume sets the stage for the series’ dark fantasy and psychological elements, exploring themes of perseverance, personal growth, and the emotional toll of repeated failures. The narrative balances high-stakes adventure with intricate character development, making it both thrilling and emotionally resonant. The success of Re:Zero, Vol. 1 led to multiple sequels, manga adaptations, and an anime series, earning Nagatsuki international recognition in the isekai genre.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1465759706i/28603206.jpg",
                "authorIds": [11],
                "genreIds": [7, 8, 9, 10, 11, 14]
            },
            {
                "title": "Overlord, Vol. 1",
                "pages": 256,
                "publishedDate": "2012-07-30",
                "description": "Overlord, Vol. 1 is the first volume of Kugane Maruyama’s dark fantasy light novel series Overlord. The story follows Momonga, a powerful player who becomes trapped in the virtual reality game Yggdrasil as his skeletal “Overlord” avatar when the game’s servers shut down. Unlike typical isekai protagonists, Momonga retains his powers and begins exploring the new reality, commanding the NPCs of his guild and seeking to understand the world around him. The novel combines elements of strategy, adventure, and morality, focusing on power dynamics, loyalty, and leadership. Its dark tone, intricate world-building, and unique protagonist perspective distinguish it within the isekai genre. Overlord, Vol. 1’s popularity led to manga adaptations, an anime series, and international recognition, cementing Maruyama’s reputation in contemporary Japanese fantasy literature.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1465631270i/27415391.jpg",
                "authorIds": [12],
                "genreIds": [7, 8, 9, 10, 14]
            },
            {
                "title": "That Time I Got Reincarnated as a Slime, Vol. 1",
                "pages": 304,
                "publishedDate": "2014-05-30",
                "description": "That Time I Got Reincarnated as a Slime, Vol. 1 is the first volume of the light novel series by Fuse. The story follows Satoru Mikami, an ordinary man who is killed and reincarnated in a fantasy world as a slime named Rimuru Tempest. Unlike typical reincarnation tales, Rimuru gains unique abilities, including the power to absorb and mimic other creatures, allowing him to grow stronger and form alliances. The novel blends action, adventure, and world-building, emphasizing themes of community, diplomacy, and leadership alongside classic fantasy battles. Its approachable storytelling and creative magic system helped the series gain popularity among fans of the isekai genre. Vol. 1’s success led to manga adaptations, an anime series, and international recognition, establishing Fuse as a notable author in modern Japanese fantasy literature.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1513842185i/36440692.jpg",
                "authorIds": [13],
                "genreIds": [7, 8, 9, 10, 14]
            },
            # Horror (17-19)
            {
                "title": "The Shining",
                "pages": 447,
                "publishedDate": "1977-01-28",
                "description": "The Shining is a psychological horror novel by Stephen King. The story follows Jack Torrance, a struggling writer and recovering alcoholic who accepts a position as the winter caretaker of the isolated Overlook Hotel in the Colorado Rockies. He moves there with his wife Wendy and young son Danny, who possesses psychic “shining” abilities that allow him to perceive the hotel’s malevolent supernatural forces. As the isolation and the hotel’s dark influence intensify, Jack’s sanity deteriorates, leading to escalating danger for his family. The novel explores themes of addiction, family dynamics, and the interplay of psychological and supernatural horror. The Shining has been widely acclaimed for its suspenseful storytelling and deep character development and was famously adapted into a classic 1980 film directed by Stanley Kubrick, solidifying its place in horror literature and pop culture.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1353277730i/11588.jpg",
                "authorIds": [14],
                "genreIds": [5, 11, 12, 25]
            },
            {
                "title": "Dracula",
                "pages": 418,
                "publishedDate": "1897-05-26",
                "description": "Dracula is a classic Gothic horror novel by Bram Stoker. The story follows Count Dracula, a centuries-old vampire from Transylvania, as he attempts to relocate to England and spread his vampiric curse. The novel is told through diary entries, letters, and newspaper articles, offering multiple perspectives on the events. The plot centers on Dracula’s confrontation with Professor Abraham Van Helsing and a group of allies who strive to stop his predations while exploring themes of fear, sexuality, and the clash between modernity and ancient superstition. Stoker’s vivid descriptions and suspenseful narrative established many conventions of vampire fiction. Dracula has had a profound impact on literature and popular culture, inspiring countless adaptations in film, theater, and other media, and remains a foundational work in horror fiction.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1387151694i/17245.jpg",
                "authorIds": [15],
                "genreIds": [11, 13, 18]
            },
            {
                "title": "It",
                "pages": 1138,
                "publishedDate": "1986-09-15",
                "description": "It is a psychological horror novel by Stephen King that alternates between two time periods to follow a group of friends known as the Losers’ Club. They confront a malevolent, shape-shifting entity—most commonly taking the form of Pennywise the Clown—that preys on the children of Derry, Maine. The novel explores themes of childhood trauma, memory, fear, and the cyclical nature of evil, blending supernatural horror with deeply human struggles. King’s narrative alternates between the characters’ experiences as children and their return to Derry as adults to face the entity again. It is celebrated for its rich character development, suspenseful storytelling, and enduring psychological horror. The book has inspired multiple adaptations, including a 1990 television miniseries and the widely successful 2017–2019 film duology, cementing its place in modern horror culture.",
                "coverImage": "https://m.media-amazon.com/images/S/compressed.photo.goodreads.com/books/1334416842i/830502.jpg",
                "authorIds": [14],
                "genreIds": [11, 12, 18, 25]
            }
        ]

        for b in books_data:
            new_book = Book(
                title=b["title"],
                description=b["description"],
                pages=b["pages"],
                published_date=datetime.strptime(b["publishedDate"], "%Y-%m-%d").date(),
                cover_image=b["coverImage"]
            )
            new_book.authors = [db_authors[aid] for aid in b["authorIds"]]
            new_book.genres = [db_genres[gid] for gid in b["genreIds"]]
            db.add(new_book)

        # 4. SEED USERS, STAFF & ADMIN
        print("Injecting Users, Staff, and Admin...")
        default_password = os.getenv("DEFAULT_PASSWORD")
        if not default_password:
            raise ValueError("DEFAULT_PASSWORD is not set in .env")

        hashed_password = get_password_hash(default_password)

        users_to_seed = [
            {"username": "testuser1", "email": "user1@test.com", "role": UserRole.user},
            {"username": "testuser2", "email": "user2@test.com", "role": UserRole.user},
            {"username": "testuser3", "email": "user3@test.com", "role": UserRole.user},
            {"username": "teststaff1", "email": "staff1@test.com", "role": UserRole.staff},
            {"username": "teststaff2", "email": "staff2@test.com", "role": UserRole.staff},
            {"username": "admin", "email": "admin@test.com", "role": UserRole.admin},
        ]

        for u in users_to_seed:
            db.add(User(
                username=u["username"],
                email=u["email"],
                password=hashed_password,
                role=u["role"]
            ))

        db.commit()
        print("✅ All tables dropped, recreated, and successfully seeded!")

    except Exception as e:
        db.rollback()
        print(f"❌ Seeding failed: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
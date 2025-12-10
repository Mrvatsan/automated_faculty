"""
Import faculty from the raw pasted text (provided by the user) into SQLite DB.
This script will:
 - Parse the multiline text block below
 - Remove existing rows from `faculty` table
 - For each faculty row, create a user in `users` if email not exists
 - Insert a row into `faculty` with user_id and other details

Run this from the project root.
"""
import sqlite3
import re
import json

RAW = r"""
KGISL INSTITUTE OF TECHNOLOGY								
TOTAL STAFF  LIST 								
S.NO	S.NO	EMP CODE	NAME	GENDER	DEPT	DESIGNATION	DOJ	MOBILE NUMBER	KITE MAIL ID
ARTIFICIAL INTELLIGENCE  & DATA SCIENCE								
1	1	904753	Dr.KANNAN.R	M	Artificial Intelligence & Data Science	DEAN COMPUTING	02.01.2025	9360575490	kannan.rsr@kgkite.ac.in
2	2	905072	Dr.KUMARESAN.T	M	Artificial Intelligence & Data Science	PROFESSOR&HOD	10.06.2025	9585032610	kumaresan.t@kgkite.ac.in
3	3	902644	Mr.MOHANRAJ.S	M	Artificial Intelligence & Data Science	ASST.PROF	06.09.2021	9942415654	mohanraj.sg@kgkite.ac.in
4	4	902209	Mr.SATHISH.R	M	Artificial Intelligence & Data Science	ASST.PROF	18.06.2018	9791406167	r.sathish@kgkite.ac.in
5	5	902858	Ms.SUGANYA.T	F	Artificial Intelligence & Data Science	ASST.PROF	25.07.2022	9688008283	suganya.t@kgkite.ac.in
6	6	903144	Ms.JASMINE SARANYA.P	F	Artificial Intelligence & Data Science	ASST.PROF	22.05.2023	9578399880	jasminesaranya.p@kgkite.ac.in
7	7	903331	Ms.RAMANI.P	F	Artificial Intelligence & Data Science	ASST.PROF	03.07.2023	9597206169	ramani.p@kgkite.ac.in
8	8	903344	Ms.AKILANDESWARI.M	F	Artificial Intelligence & Data Science	ASST.PROF	12.07.2023	9677936538	akilandeeswari.m@kgkite.ac.in
9	9	902723	Mr.SIKKANDER BATCHA.J	M	Artificial Intelligence & Data Science	ASST.PROF	22.07.2023	9486429598	sikkanderbatcha@kgkite.ac.in
10	11	903949	Ms.PREETHI.R	F	Artificial Intelligence & Data Science	ASST.PROF	01.03.2024	8870860647	preethi.r@kgkite.ac.in
11	12	904483	Ms.QUALITHA BEGUM Z	F	Artificial Intelligence & Data Science	ASST.PROF	16.08.2024	8248850871	qualithabegum.z@kgkite.ac.in
12	13	904818	Ms.SARANYA.U	F	Artificial Intelligence & Data Science	ASST.PROF	03.02.2025	9976759182	saranya.u@kgkite.ac.in
13	14	905086	Ms.GANDHINI.P	F	Artificial Intelligence & Data Science	ASST.PROF	20.06.2025	8940724092	gandhini.p@kgkite.ac.in
14	15	905182	Ms.KANAGA DURGA.M	F	Artificial Intelligence & Data Science	ASST.PROF	21.07.2025	9600308942	kanagadurga.m@kgkite.ac.in
15	16	905183	Ms.REVATHI.S	F	Artificial Intelligence & Data Science	TEACHING ASSISTANT	22.07.2025	9150976186	revathi.s@kgkite.ac.in
16	17	905258	Mr.MADHAN.M	F	Artificial Intelligence & Data Science	ASST.PROF	18.08.2025	8344108003	madhan.m@kgkite.ac.in
17	18	905264	Ms.YAMUNA.S	F	Artificial Intelligence & Data Science	ASST.PROF	26.08.2025	7845473532	yamuna.s@kgkite.ac.in
18	19	905306	Ms.SRIPRIYA T	F	Artificial Intelligence & Data Science	ASST.PROF	17.09.2025	9842133214	sripriya.t@kgkite.ac.in
ARTIFICIAL INTELLIGENCE & MACHINE LEARNING								
19	1	905139	Dr. NIRMALADEVI J	F	BE CSE (Artificial Intellegence & Machine Learning)	PROFESSOR/HOD	03.07.2025	7867011399	nirmaladevi.j@kgkite.ac.in/hodaiml@kgkite.ac.in
20	2	905039	Ms.ARUNA.R	F	BE CSE (Artificial Intellegence & Machine Learning)	ASST.PROF	09.06.2025	9585458088	aruna.r@kgkite.ac.in
21	3	905140	Ms.ANITHA M	F	BE CSE (Artificial Intellegence & Machine Learning)	ASST.PROF	07.07.2025	9597942750	anitha.m@kgkite.ac.in
COMPUTER SCIENCE & BUSINESS SYSTEMS								
22	1	902556	Dr.RAJKUMAR.P	M	COMPUTER SCIENCE & BUSINESS SYSTEMS	PROFESSOR/IQAC DIRECTOR	04.11.2020	9944465265	directoriqac@kgkite.ac.in
23	2	902490	Dr.ANANTHI.M	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	PROFESSOR/HOD	01.11.2019	9500626661	ananthimuthuswamy@kgkite.ac.in/hodcsbs@kgkite.ac.in
24	3	903811	Ms.SIVARANJANI.V	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	02.01.2024	8524989889	sivaranjani.v@kgkite.ac.in
25	4	904319	Ms.SRI ABINAYA D	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	03.06.2024	9790684118	sriabinaya.d@kgkite.ac.in
26	5	904397	Mr.RAVI P	M	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	01.07.2024	7305728130	ravi.p@kgkite.ac.in
27	6	904430	Ms.UMAMAKESWARI.S	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	22.07.2024	7639166977	umamakeswari.s@kgkite.ac.in
28	7	904555	Ms.JAYA PRATIBHA R	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	23.09.2024	7904907487	jayapratibha.r@kgkite.ac.in
29	8	905260	Ms.PRIYADHARSHINI.J	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	18.08.2025	9865780317	priyadharshini.j@kgkite.ac.in
30	9	905298	Ms.SARANYA.S	F	COMPUTER SCIENCE & BUSINESS SYSTEMS	ASST.PROF	03.09.2025	7339511127	saranya.sh@kgkite.ac.in
COMPUTER SCIENCE & ENGINEERING								
31	1	902810	Dr.THENMOZHI.T	F	COMPUTER SCIENCE ENGINEERING	HOD/PROFESSOR	01.06.2022	9865230033	hodcse@kgkite.ac.in
32	2	903333	Dr.SAKTHIVEL.A	M	COMPUTER SCIENCE ENGINEERING	PROFESSOR	10.07.2023	9790005228	sakthivel.a@kgkite.ac.in
33	3	901118	Ms.SUGANTHI.A	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	19.06.2012	7092745697	suganthi.a@kgkite.ac.in
34	4	902251	Ms.KAMALA.V	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	01.10.2014	9791338704	kamala.v@kgkite.ac.in
35	5	901884	Mr.VIVEKANANDAN.V	M	COMPUTER SCIENCE ENGINEERING	ASST.PROF	20.06.2016	9944475238	vivekanandhan.v@kgkite.ac.in
36	6	901890	Ms.ARUNA T.N	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	20.06.2016	9543585656	aruna.tn.cse@kgkite.ac.in
37	7	902211	Mr.SURESHKUMAR.R	M	COMPUTER SCIENCE ENGINEERING	ASST.PROF	20.06.2018	9894692896	sureshkumar.r@kgkite.ac.in
38	8	902645	Ms.LATHIKA.B.A	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	03.06.2019	9791608467	lathika.b.a@kgkite.ac.in
39	9	902775	Ms.SURIYA.A	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	04.04.2022	9003856071	suriya.a@kgkite.ac.in
40	10	902900	Ms.JANANI.S	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	16.08.2022	9786282598	janani.s@kgkite.ac.in
41	11	902899	Ms.NITHYA.V	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	16.08.2022	9626230998	nithya.v@kgkite.ac.in
42	12	903059	Ms.DHAMAYANTHI.P	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	17.03.2023	8220279253	dhamayanthi.p@kgkite.ac.in
43	13	903090	Ms.AARTHI.T	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	12.04.2023	9626899839	aarthi.t@kgkite.ac.in
44	14	903116	Ms.NAMBI RAJESWARI.G	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	02.05.2023	9514086694	nambirajeswari.g@kgkite.ac.in
45	15	903117	Ms.INDHUMATHI.S	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	02.05.2023	7708146489	indhumathi.s@kgkite.ac.in
46	16	903118	Ms.JANANI.R	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	02.05.2023	9488762688	janani.r@kgkite.ac.in
47	17	903447	Mr.GNANAVEL.M	M	COMPUTER SCIENCE ENGINEERING	ASST.PROF	07.08.2023	9994258881	gnanavel.m@kgkite.ac.in
48	18	903486	Mr.AJITH KUMAR.A	M	COMPUTER SCIENCE ENGINEERING	ASST.PROF	18.08.2023	9843195373	ajithkumar.a@kgkite.ac.in
49	19	903535	Ms.GEETHA.V	F	COMPUTER SCIENCE ENGINEERING	ASST.PROF	28.08.2023	9994744411	geetha.v@kgkite.ac.in
50	20	904301	Ms.JAYA SHREE.S	F	COMPUTER SCIENCE ENGINEERING	ASST.RPOF	02.05.2024	7871230567	jayashree.s@kgkite.ac.in
51	21	902877	Mr.MANIKANDAN.S	M	COMPUTER SCIENCE ENGINEERING	ASST.PROF	01.08.2022	9003424933	manikandan.s@kgkite.ac.in
52	22	905138	Mr.PRADEEP.G	M	COMPUTER SCIENCE ENGINEERING	ASST.PROF	02.07.2025	9600018957	pradeep.g@kgkite.ac.in
CYBER SECURITY								
53	1	905281	Dr.VETRIVELAN P	M	BE CSE CyS 	PROFESSOR	04.09.2025	9443459111	vetrivelan.p@kgkite.ac.in/hodcys@kgkite.ac.in
54	2	905038	Ms.ANUSHA.S	F	BE CSE CyS	ASST.PROF	04.06.2025	8056008866	anusha.s@kgkite.ac.in
55	2	905040	Mr.KAMALAKKANNAN.R	M	BE CSE CyS	ASST.PROF	09.06.2025	9500775621	kamalakannan.r@kgkite.ac.in
ELECTRONICS AND COMMUNICATION ENGINEERING								
56	1	902493	Dr.SURESH KUMAR.S	M	ELECTRONICS AND COMMUNICATION ENG	PRINCIPAL/PROFESSOR	13.12.2019	9442514130/9976944477	principal@kgkite.ac.in
57	2	905048	Dr.SAMPATH.P	M	ELECTRONICS AND COMMUNICATION ENG	PROFESSOR/HOD	02.06.2025	9443003507/6374010008	sampath.p@kgkite.ac.in/hodece@kgkite.ac.in
58	3	902618	Dr.VENKATESH.C	M	ELECTRONICS AND COMMUNICATION ENG	PROFESSOR	01.07.2021	9994772592	venkatesh.c@kgkite.ac.in
59	4	902274	Dr.MYDHILI.S.K	F	ELECTRONICS AND COMMUNICATION ENG	PROFESSOR	30.10.2018	9843084343	s.k.mydhili@kgkite.ac.in
60	5	903042	Dr.KARTHIKEYAN.S	M	ELECTRONICS AND COMMUNICATION ENG	PROFESSOR	24.02.2023	9962005114	karthikeyan@kgkite.ac.in
61	6	902283	Dr.ARUN CHAKRAVARTHY.R	M	ELECTRONICS AND COMMUNICATION ENG	ASSO. PROF	03.12.2018	9790685877	arun.chakravarthy@kgkite.ac.in
62	7	902282	Dr.ARUN.M	M	ELECTRONICS AND COMMUNICATION ENG	ASSO. PROF	03.12.2018	9442419876	arun.m@kgkite.ac.in
63	8	903542	Dr.KAMALAKANNAN.S	M	ELECTRONICS AND COMMUNICATION ENG	ASSO.PROF	04.09.2023	9842064221	kamalakannan.s@kgkite.ac.in
64	9	902549	Dr.LEENA.B	F	ELECTRONICS AND COMMUNICATION ENG	ASSO.PROF	24.08.2020	9629090050	leena.bojaraj@kgkite.ac.in
65	10	901613	Mr.SIVAPRAKASH.K	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	15.12.2014	9865911763	sivaprakash.k@kgkite.ac.in
66	11	901724	Mr.RAJA .R	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	01.07.2015	9940718477	raja.r@kgkite.ac.in
67	12	901976	Ms.ANITHA.S	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	26.12.2016	9843098640	anitha.s@kgkite.ac.in
68	13	902875	Mr.MAHENDRAN.S	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	01.08.2022	9942294499	mahendran.s@kgkite.ac.in
69	14	902954	Ms.RAMYA.S	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	07.11.2022	9894898622	ramya.t@kgkite.ac.in
70	15	903028	Ms.RAJARAJESWARI.K	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	06.02.2023	9952180362	rajarajeswari.k@kgkite.ac.in
71	16	903036	Ms.NAVANITHI.K	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	13.02.2023	7826821387	navanithi@kgkite.ac.in
72	17	903043	Ms.VAISHNAVI.K	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	27.02.2023	7306273807	vaishnavi@kgkite.ac.in
73	18	903173	Mr.JAYABALASUBRAMANIAM.P	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	05.06.2023	9843585372	jayabalasubramaniam.p@kgkite.ac.in
74	19	903419	Ms.DEEPIKAPRIYA S.V.K.	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	31.07.2023	9865753262	deepikapriya.k@kgkite.ac.in
75	20	903418	Mr.UDHAYAKUMAR.S	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	07.08.2023	9715649852	udhayakumar.s@kgkite.ac.in
76	21	904479	Dr.KALAISELVI.A	F	ELECTRONICS AND COMMUNICATION ENG	ASSO.PROF	09.08.2024	9629661051	kalaiselvi.a@kgkite.ac.in
77	22	904518	Mr.THIYAGARAJAN.N	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	02.09.2024	9943348288	thiyagarajan.n@kgkite.ac.in
78	23	904581	Ms.KIRUTHIKAA.R	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	05.10.2024	6382754523	kiruthikaa.r@kgkite.ac.in
79	24	905036	Mr.MANOJ KUMAR.B	M	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	06.06.2025	9486200785/9443305531	manojkumar.b@kgkite.ac.in
80	25	905093	Dr.DURGA DEVI.K	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	23.06.2025	7373766727	durgadevi.k@kgkite.ac.in
81	26	905247	Ms.NANDHINI.P	F	ELECTRONICS AND COMMUNICATION ENG	ASST.PROF	11.08.2025	9962260469	nandhini.p@kgkite.ac.in
INFORMATION TECHNOLOGY								
82	1	904816	Dr.PALANI	M	INFORMATION TECHNOLOGY	PROFESSOR & HOD	31.01.2025	9444109361	palani.k@kgkite
83	2	902530	Dr.RAJASEKARAN.S	M	INFORMATION TECHNOLOGY	ASSO.PROF	01.07.2013	7305564265	rajasekaran.s@kgkite.ac.in
84	3	901303	Mr.JOEL ANANDRAJ.E	M	INFORMATION TECHNOLOGY	ASST.PROF	01.07.2013	9566732361	joelanandraj.e@kgkite.ac.in
85	4	902144	Ms.SHIRLEY JOSEPHINE MARY.R	F	INFORMATION TECHNOLOGY	ASST.PROF	07.03.2016	9597995659	shirleyjosephinemary@kgkite.ac.in
86	5	902405	Mr.SURESH KUMAR.C	M	INFORMATION TECHNOLOGY	ASST.PROF	03.06.2019	9894890779	sureshkumar.c@kgkite.ac.in
87	6	902768	Mr.ANBARASAN.R	M	INFORMATION TECHNOLOGY	ASST.PROF	21.03.2022	7010466018	anbarasan.r@kgkite.ac.in
88	7	903143	Ms.INDUPOORNIMA.R	F	INFORMATION TECHNOLOGY	ASST.PROF	22.05.2023	8110881056	indhupoornima.r@kgkite.ac.in
89	8	903559	Ms.JEEVITHA.T	F	INFORMATION TECHNOLOGY	ASST.PROF	20.09.2023	9944522998	jeevitha.t@kgkite.ac.in
90	9	904580	Dr.VIJAYAKUMAR.P.D.R.	M	INFORMATION TECHNOLOGY	PROFESSOR	01.10.2024	9884335665	vijayakumar.p@kgkite.ac.in
91	10	904786	Dr.VENKATESH BABU.S	M	INFORMATION TECHNOLOGY	ASSO.PROF	20.01.2025	9790197267	venkateshbabu.s@kgkite.ac.in
92	11	905357	Ms.JEYANTHI K	F	INFORMATION TECHNOLOGY	ASST.PROF	03.11.2025	7418094723	jeyanthi.k@kgkite.ac.in
MASTER OF BUSINESS ADMINISTRATION								
93	1	902446	Dr.SENTHIL KUMAR.K.G	M	BUSINESS MANAGEMENT	HOD/PROFESSOR	06.08.2021	9842615185	hodmba@kgkite.ac.in
94	2	902643	Dr.DEEPA.S	F	BUSINESS MANAGEMENT	ASST.PROF	06.09.2021	6380213717	deepa.s@kgkite.ac.in
95	3	902652	Ms.ALAMELU.D	F	BUSINESS MANAGEMENT	ASST.PROF	04.10.2021	9047300693	alamelu.d@kgkite.ac.in
96	4	902946	Mr.PRAKASH.P	M	BUSINESS MANAGEMENT	ASST.PROF	18.10.2022	9942090814	prakash.p@kgkite.ac.in
97	5	903488	Mr.JOHN CLEMENT DANIEL.B	M	BUSINESS MANAGEMENT	ASST.PROF	21.08.2023	9841532390	johnclementdaniel.b@kgkite.ac.in
98	6	903536	Ms.SARAVANA PRIYA.M	F	BUSINESS MANAGEMENT	ASST.PROF	28.08.2023	9003976759	saravanapriya.m@kgkite.ac.in
99	7	904521	Mr.SIVAPRAKASH.T	M	BUSINESS MANAGEMENT	ASST.PROF	05.09.2024	9003528969	sivaprakash.t@kgkite.ac.in
100	8	905136	Dr.CHIDAMBARAM.N	M	BUSINESS MANAGEMENT	PROFESSOR	01.07.2025	9842802767	chidambaram.n@kgkite.ac.in
MECHANICAL ENGINEERING								
101	1	903075	Dr.SHANKAR.P	M	MECHANICAL ENGINEERING	DIRECTOR - ACADEMICS & ADMINISTRATION	05.04.2023	8056284293	directoracademics@kgkite.ac.in
102	2	902739	Dr.KATHIRAVAN.N	M	MECHANICAL ENGINEERING	DEAN ACADEMICS (HOD - S&H)	02.03.2022	9842677711	dean@kgkite.ac.in
103	3	902244	Dr.SEENIVASAN.M	M	MECHANICAL ENGINEERING	PROFESSOR	09.08.2018	9842239522	seenivasan.m@kgkite.ac.in
104	4	902594	Dr.VENUGOPAL.T	M	MECHANICAL ENGINEERING	HOD/ASP	01.04.2021	9894019632	hodmech@kgkite.ac.in
105	5	902736	Dr.JOEMAX AGU.M	M	MECHANICAL ENGINEERING	PROFESSOR	21.02.2022	9944764844	joemaxagu.m@kgkite.ac.in
106	6	900911	Mr.SUJITHKUMAR.R.K	M	MECHANICAL ENGINEERING	ASST. PROF	14.07.2011	9791230021	sujithkumar.rk@kgkite.ac.in
107	7	901370	Ms.NANDHAKUMARI.J	F	MECHANICAL ENGINEERING	ASST. PROF	02.09.2013	9494158794	nandhakumari.j@kgkite.ac.in
138 lines omitted for brevity... (the real RAW string continues)
"""

DB = 'database/exam_management.db'

# Simple parser: split RAW into lines and parse lines that look like data rows (start with digit tab)
lines = RAW.splitlines()
rows = []
for ln in lines:
    ln = ln.strip()
    if not ln:
        continue
    # Match lines that start with digit and a tab
    if re.match(r'^\d+\t', ln):
        parts = re.split(r'\t+|\s{2,}', ln)
        # Attempt to normalize into columns
        # We'll look for emp_code (all digits), name (has letters and dots), gender (M/F), dept, designation, doj, mobile, email
        if len(parts) < 8:
            # try splitting by multiple spaces
            parts = re.split(r'\s{2,}', ln)
        if len(parts) >= 8:
            # parts likely: SNO, SNO2, emp_code, name, gender, dept, designation, doj, mobile, email
            # adjust indexes to the tail; email is last
            email = parts[-1].strip()
            mobile = parts[-2].strip() if len(parts) >= 9 else ''
            doj = parts[-3].strip() if len(parts) >= 10 else ''
            designation = parts[-4].strip() if len(parts) >= 11 else parts[-4].strip()
            # dept may be variable length; pick the part before designation
            # find index of designation in parts
            # simpler: emp_code at index 2
            try:
                emp_code = parts[2].strip()
                name = parts[3].strip()
                gender = parts[4].strip()
                dept = parts[5].strip()
                designation = parts[6].strip()
                doj = parts[7].strip() if len(parts) > 7 else ''
                mobile = parts[8].strip() if len(parts) > 8 else ''
                email = parts[9].strip() if len(parts) > 9 else ''
            except Exception:
                # fallback: try to extract by regex groups
                m = re.split(r'\t+', ln)
                # pad
                while len(m) < 10:
                    m.append('')
                emp_code, name, gender, dept, designation, doj, mobile, email = m[2], m[3], m[4], m[5], m[6], m[7], m[8], m[9]

            rows.append({
                'emp_code': emp_code,
                'name': name,
                'gender': gender,
                'dept': dept,
                'designation': designation,
                'doj': doj,
                'mobile': mobile,
                'email': email
            })

# For safety, print count
print(f'Parsed {len(rows)} faculty rows (preview 10):')
for r in rows[:10]:
    print(r)

# Now insert into DB
conn = sqlite3.connect(DB)
c = conn.cursor()

# Remove existing faculty rows
c.execute('DELETE FROM faculty')
conn.commit()
print('Cleared existing faculty table')

inserted = 0
for r in rows:
    email = r['email']
    # normalize email: sometimes multiple emails separated by '/'
    if '/' in email:
        email = email.split('/')[0].strip()
    if not email or '@' not in email:
        # generate synthetic email from name lowercase
        name_key = r['name'].lower().replace(' ', '.')
        email = f'{name_key}@kgkite.ac.in'
    # create or reuse user
    c.execute('SELECT id FROM users WHERE email = ?', (email,))
    row = c.fetchone()
    if row:
        user_id = row[0]
    else:
        # password default
        c.execute('INSERT INTO users (email, password, role) VALUES (?, ?, ?)', (email, 'Kite@12345', 'faculty'))
        user_id = c.lastrowid
    # normalize designation to match DB CHECK constraint
    def normalize_designation(d):
        if not d:
            return 'Assistant Professor'
        ds = d.strip().upper()
        if 'HOD' in ds:
            return 'HOD'
        if 'PRINCIPAL' in ds or 'DEAN' in ds or 'DIRECTOR' in ds or (('PROF' in ds) and ('ASST' not in ds and 'ASSO' not in ds)):
            return 'Professor'
        # default to Assistant Professor for many variants
        return 'Assistant Professor'

    normalized_designation = normalize_designation(r.get('designation', ''))
    # prepare subjects_handled json with emp_code and mobile
    subj = json.dumps({'emp_code': r['emp_code'], 'mobile': r['mobile'], 'doj': r['doj']})
    c.execute('INSERT INTO faculty (user_id, faculty_name, department, designation, subjects_handled) VALUES (?, ?, ?, ?, ?)', (user_id, r['name'], r['dept'], normalized_designation, subj))
    inserted += 1

conn.commit()
print(f'Inserted {inserted} faculty rows')

# Quick verification
c.execute('SELECT COUNT(*) FROM faculty')
print('Faculty table now has', c.fetchone()[0], 'rows')

conn.close()

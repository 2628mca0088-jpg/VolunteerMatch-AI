from datetime import date, time, timedelta, datetime
from sqlalchemy.orm import Session
from app.models.models import (
    User, UserRole, VolunteerProfile, NGOProfile, Skill, Interest, VolunteerSkill, VolunteerInterest,
    AvailabilitySlot, Opportunity, Application, ApplicationStatus, Task, TaskStatus, Event, EventAssignment,
    ParticipationRecord, Notification, Achievement, VolunteerAchievement, Feedback
)
from app.core.security import get_password_hash


def _get_or_create_skill(db, name):
    s = db.query(Skill).filter(Skill.name.ilike(name)).first()
    if not s:
        s = Skill(name=name); db.add(s); db.flush()
    return s

def _get_or_create_interest(db, name):
    i = db.query(Interest).filter(Interest.name.ilike(name)).first()
    if not i:
        i = Interest(name=name); db.add(i); db.flush()
    return i

def seed_demo_data(db: Session):
    if db.query(User).filter(User.email == "admin@demo.com").first():
        return  # already seeded

    # Achievements
    ach_defs = [
        ("first_activity","First Volunteer Activity","Completed your first volunteering activity.","award"),
        ("hours_10","10 Hours Completed","Contributed 10 volunteer hours.","clock"),
        ("hours_25","25 Hours Completed","Contributed 25 volunteer hours.","star"),
        ("hours_50","50 Hours Completed","Contributed 50 volunteer hours.","trophy"),
        ("community_champion","Community Champion","Made a sustained impact across activities.","heart"),
    ]
    ach_objs = {}
    for code,name,desc,icon in ach_defs:
        a = Achievement(code=code,name=name,description=desc,icon=icon)
        db.add(a); db.flush(); ach_objs[code]=a

    # Admin
    admin = User(email="admin@demo.com", hashed_password=get_password_hash("Demo@123"), full_name="Platform Admin", role=UserRole.admin, city="New Delhi", is_verified=True)
    db.add(admin); db.flush()

    # NGOs
    ngos_data = [
        ("ngo@demo.com","Green Earth Foundation","Anita Sharma","New Delhi","Environment NGO focused on urban sustainability and tree plantation.","Environment","https://greenearth.example.org","verified"),
        ("hope@demo.com","Hope for All","Rahul Mehta","Mumbai","Community development NGO supporting education and women empowerment.","Community Development","https://hopeforall.example.org","verified"),
        ("care@demo.com","Care & Cure","Dr. Priya Nair","Bengaluru","Healthcare outreach and awareness programs for underserved communities.","Healthcare","https://carecure.example.org","verified"),
        ("learn@demo.com","Bright Minds","Suresh Iyer","Chennai","Education-focused NGO providing tutoring and mentoring for children.","Education","https://brightminds.example.org","pending"),
        ("paws@demo.com","Paws & Claws","Neha Kapoor","Pune","Animal welfare organization for rescue and adoption drives.","Animal Welfare","https://pawsclaws.example.org","verified"),
    ]
    ngo_users = []
    for email, org, person, city, desc, otype, web, vstatus in ngos_data:
        u = User(email=email, hashed_password=get_password_hash("Demo@123"), full_name=person, role=UserRole.ngo, city=city, is_verified=(vstatus=="verified"))
        db.add(u); db.flush()
        p = NGOProfile(user_id=u.id, organization_name=org, description=desc, organization_type=otype, website=web, verification_status=vstatus)
        db.add(p); db.flush()
        ngo_users.append((u,p))

    # Volunteers
    vols = [
        ("volunteer@demo.com","Aarav Patel","Ahmedabad","Teaching,Communication,Social Work","Education,Community Development","Intermediate","onsite","recurring",["Saturday","Sunday"]),
        ("meera@demo.com","Meera Singh","New Delhi","Environmental Awareness,Event Management,Communication","Environment,Community Development","Experienced","hybrid","recurring",["Saturday","Sunday","Wednesday"]),
        ("kabir@demo.com","Kabir Khan","Mumbai","Programming,Content Writing,Graphic Design","Education,Women Empowerment","Experienced","remote","recurring",["Monday","Tuesday","Thursday"]),
        ("riya@demo.com","Riya Das","Kolkata","Healthcare,Communication,Social Work","Healthcare,Child Welfare","Intermediate","onsite","recurring",["Friday","Saturday"]),
        ("dev@demo.com","Dev Sharma","Bengaluru","Programming,Teaching,Communication","Education,Community Development","Intermediate","hybrid","recurring",["Saturday","Sunday"]),
        ("ananya@demo.com","Ananya Roy","Chennai","Teaching,Content Writing,Communication","Education,Child Welfare","Beginner","remote","one-time",["Sunday"]),
        ("vikram@demo.com","Vikram Rao","Hyderabad","Event Management,Fundraising,Communication","Community Development,Disaster Relief","Experienced","onsite","recurring",["Saturday","Sunday"]),
        ("sana@demo.com","Sana Ali","Pune","Graphic Design,Content Writing,Social Work","Animal Welfare,Environment","Intermediate","hybrid","recurring",["Saturday","Friday"]),
        ("arjun@demo.com","Arjun Verma","Jaipur","Teaching,Environmental Awareness","Environment,Education","Beginner","onsite","one-time",["Sunday"]),
        ("isha@demo.com","Isha Gupta","New Delhi","Fundraising,Communication,Event Management","Women Empowerment,Community Development","Intermediate","onsite","recurring",["Saturday","Sunday"]),
        ("rohan@demo.com","Rohan Joshi","Mumbai","Healthcare,Social Work,Communication","Healthcare,Disaster Relief","Experienced","onsite","recurring",["Saturday","Monday"]),
        ("tanya@demo.com","Tanya Malhotra","Bengaluru","Programming,Graphic Design,Content Writing","Education,Environment","Intermediate","remote","recurring",["Tuesday","Thursday","Saturday"]),
        ("karan@demo.com","Karan Gill","Chandigarh","Event Management,Teaching","Child Welfare,Education","Beginner","onsite","one-time",["Sunday"]),
        ("pooja@demo.com","Pooja Nair","Bengaluru","Healthcare,Teaching,Communication","Healthcare,Education","Experienced","hybrid","recurring",["Saturday","Sunday","Wednesday"]),
        ("sameer@demo.com","Sameer Jain","Delhi","Social Work,Fundraising,Communication","Community Development,Child Welfare","Intermediate","onsite","recurring",["Saturday"]),
    ]
    vol_profiles = []
    for email,name,city,skills,interests,exp,mode,atype,days in vols:
        u = User(email=email, hashed_password=get_password_hash("Demo@123"), full_name=name, role=UserRole.volunteer, city=city, is_verified=True, phone="9000000000")
        db.add(u); db.flush()
        p = VolunteerProfile(user_id=u.id, bio=f"Passionate volunteer interested in making a difference. Based in {city}.", experience_level=exp, preferred_work_mode=mode, availability_type=atype, preferred_hours_per_week=5, preferred_distance_km=25)
        db.add(p); db.flush()
        for sname in skills.split(","):
            sk=_get_or_create_skill(db, sname.strip())
            db.add(VolunteerSkill(profile_id=p.id, skill_id=sk.id))
        for iname in interests.split(","):
            it=_get_or_create_interest(db, iname.strip())
            db.add(VolunteerInterest(profile_id=p.id, interest_id=it.id))
        for d in days:
            db.add(AvailabilitySlot(profile_id=p.id, day_of_week=d, start_time=time(9,0), end_time=time(13,0)))
        vol_profiles.append((u,p))
    db.flush()

    # Opportunities
    today = date.today()
    opps_data = [
        (0,"Community Tree Plantation Drive","Join our weekend plantation drive to green the city and raise environmental awareness.","Environment","Environmental Awareness,Event Management","Communication",20,today+timedelta(days=7),today+timedelta(days=7),time(8,0),time(12,0),"City Park","New Delhi","onsite","Beginner","Help plant saplings, coordinate volunteers, and engage the community.","1 day"),
        (0,"Recycling Awareness Workshop","Conduct workshops in schools about recycling and waste segregation.","Environment","Teaching,Communication","Content Writing",5,today+timedelta(days=10),today+timedelta(days=10),time(10,0),time(13,0),"Green Earth Center","New Delhi","onsite","Intermediate","Prepare materials and deliver sessions to students.","1 day"),
        (1,"After-School Math Tutoring","Tutor underprivileged children in basic math and confidence building.","Education","Teaching,Communication","Programming",8,today+timedelta(days=3),today+timedelta(days=30),time(16,0),time(18,0),"Hope Community Center","Mumbai","onsite","Beginner","Teach math basics and mentor children.","1 month"),
        (1,"Women Empowerment Digital Skills","Teach basic digital skills to women from local communities.","Women Empowerment","Teaching,Programming,Communication","Content Writing",6,today+timedelta(days=14),today+timedelta(days=45),time(11,0),time(14,0),"Hope Learning Lab","Mumbai","hybrid","Intermediate","Conduct digital literacy sessions and create simple guides.","6 weeks"),
        (2,"Community Health Camp Support","Assist doctors and staff during a free community health camp.","Healthcare","Healthcare,Communication","Social Work",15,today+timedelta(days=5),today+timedelta(days=5),time(9,0),time(15,0),"Care & Cure Clinic","Bengaluru","onsite","Intermediate","Registration desk, patient guidance, basic support.","1 day"),
        (2,"Health Awareness Content Creator","Create social media content for health awareness campaigns.","Healthcare","Content Writing,Graphic Design","Communication",3,today+timedelta(days=2),today+timedelta(days=20),None,None,"Remote","Bengaluru","remote","Beginner","Design posts and write health tips.","3 weeks"),
        (3,"Weekend Teaching Volunteers","Teach English and science to children on weekends.","Education","Teaching,Communication","Social Work",10,today+timedelta(days=6),today+timedelta(days=60),time(10,0),time(13,0),"Bright Minds Center","Chennai","onsite","Beginner","Teach, mentor, and track student progress.","2 months"),
        (3,"Online Mentorship for Students","Provide online mentorship and homework help for school students.","Education","Teaching,Programming","Communication",5,today+timedelta(days=4),today+timedelta(days=40),time(17,0),time(19,0),"Online","Chennai","remote","Intermediate","Mentor students via video calls.","1 month"),
        (4,"Animal Rescue Drive Support","Help with a weekend animal rescue and adoption awareness drive.","Animal Welfare","Social Work,Event Management","Communication",12,today+timedelta(days=9),today+timedelta(days=9),time(9,0),time(13,0),"Paws Shelter","Pune","onsite","Beginner","Assist with rescue logistics and visitor coordination.","1 day"),
        (4,"Pet Adoption Social Media Campaign","Design and run a social media campaign for pet adoption.","Animal Welfare","Graphic Design,Content Writing","Communication",2,today+timedelta(days=1),today+timedelta(days=21),None,None,"Remote","Pune","remote","Intermediate","Create posters and social posts.","3 weeks"),
        (0,"City River Cleanup","Volunteer for a riverbank cleanup and segregation drive.","Environment","Environmental Awareness,Social Work","Event Management",25,today+timedelta(days=12),today+timedelta(days=12),time(7,0),time(11,0),"Yamuna Bank","New Delhi","onsite","Beginner","Collect waste, segregate, and support coordination.","1 day"),
        (1,"Fundraising Gala Coordinator","Support planning and coordination of a community fundraising gala.","Community Development","Fundraising,Event Management,Communication","Graphic Design",6,today+timedelta(days=20),today+timedelta(days=20),time(15,0),time(20,0),"Community Hall","Mumbai","onsite","Experienced","Coordinate donors, vendors, and event flow.","1 day"),
        (2,"Rural Health Awareness Visit","Travel with team to nearby rural area for health awareness sessions.","Healthcare","Healthcare,Communication,Social Work","Teaching",10,today+timedelta(days=18),today+timedelta(days=18),time(8,0),time(16,0),"Rural Outreach Point","Bengaluru","onsite","Intermediate","Conduct awareness and assist camp logistics.","1 day"),
        (3,"Children's Storytelling Session","Run storytelling and reading sessions for kids.","Child Welfare","Teaching,Communication,Content Writing","Event Management",4,today+timedelta(days=8),today+timedelta(days=8),time(11,0),time(13,0),"Bright Minds Library","Chennai","onsite","Beginner","Engage children with stories and activities.","1 day"),
        (4,"Shelter Renovation Volunteer","Help paint and set up the animal shelter spaces.","Animal Welfare","Event Management,Social Work","Environmental Awareness",10,today+timedelta(days=15),today+timedelta(days=16),time(10,0),time(16,0),"Paws Shelter","Pune","onsite","Beginner","Painting, setup, and basic logistics.","2 days"),
        (1,"Community Survey Data Entry","Help digitize community survey responses (remote).","Community Development","Programming,Content Writing","Communication",4,today+timedelta(days=2),today+timedelta(days=14),None,None,"Remote","Mumbai","remote","Beginner","Enter and clean survey data in spreadsheets.","2 weeks"),
        (0,"Eco-Club School Coordinator","Coordinate eco-club activities in partner schools.","Environment","Teaching,Event Management,Communication","Environmental Awareness",5,today+timedelta(days=11),today+timedelta(days=50),time(9,0),time(12,0),"Partner Schools","New Delhi","onsite","Intermediate","Plan activities and mentor student eco-clubs.","6 weeks"),
        (2,"First Aid Training Assistant","Assist trainers during community first-aid workshops.","Healthcare","Healthcare,Communication","Teaching",6,today+timedelta(days=13),today+timedelta(days=13),time(10,0),time(14,0),"Care Center","Bengaluru","onsite","Beginner","Support training logistics and demonstrations.","1 day"),
        (1,"NGO Newsletter Writer","Write monthly newsletter stories about impact.","Community Development","Content Writing,Communication","Graphic Design",2,today+timedelta(days=3),today+timedelta(days=30),None,None,"Remote","Mumbai","remote","Intermediate","Interview volunteers and write impact stories.","1 month"),
        (3,"STEM for Girls Workshop","Run a beginner STEM workshop for girls.","Education","Programming,Teaching,Communication","Event Management",4,today+timedelta(days=21),today+timedelta(days=21),time(10,0),time(15,0),"Bright Minds Lab","Chennai","onsite","Intermediate","Deliver hands-on STEM activities.","1 day"),
    ]
    opp_objs = []
    for ngo_idx,title,desc,cause,req,pref,cap,sd,ed,st,et,loc,city,mode,exp,resp,dur in opps_data:
        o = Opportunity(ngo_id=ngo_users[ngo_idx][1].id, title=title, description=desc, cause_category=cause, required_skills=req, preferred_skills=pref, volunteers_required=cap, start_date=sd, end_date=ed, start_time=st, end_time=et, location=loc, city=city, work_mode=mode, experience_required=exp, responsibilities=resp, duration_label=dur, is_published=True)
        db.add(o); db.flush(); opp_objs.append(o)

    # Applications (create some realistic ones for demo volunteer and others)
    def make_app(vol_idx, opp_idx, status, msg):
        vol = vol_profiles[vol_idx][1]
        opp = opp_objs[opp_idx]
        # compute score
        from app.services.matching.engine import compute_match
        u = vol_profiles[vol_idx][0]
        vp = {"skills":[vs.skill.name for vs in vol.skills],"interests":[vi.interest.name for vi in vol.interests],"availability_days":[a.day_of_week for a in vol.availability],"availability_type":vol.availability_type,"experience_level":vol.experience_level,"city":u.city,"preferred_work_mode":vol.preferred_work_mode}
        op = {"required_skills":[s.strip() for s in (opp.required_skills or '').split(',') if s.strip()],"preferred_skills":[s.strip() for s in (opp.preferred_skills or '').split(',') if s.strip()],"cause_category":opp.cause_category,"description":opp.description,"start_day":opp.start_date.strftime('%A') if opp.start_date else None,"end_day":opp.end_date.strftime('%A') if opp.end_date else None,"experience_required":opp.experience_required,"city":opp.city,"work_mode":opp.work_mode}
        m = compute_match(vp, op)
        a = Application(opportunity_id=opp.id, volunteer_id=vol.id, status=ApplicationStatus(status), message=msg, match_score=m['score'], match_explanation=m['explanation'])
        db.add(a); return a

    make_app(0,2, 'pending', 'I love teaching kids and am available on weekends.')
    make_app(0,6, 'accepted', 'Happy to support weekend teaching.')
    make_app(0,13,'pending', 'Storytelling sounds wonderful.')
    make_app(1,0, 'accepted', 'I have experience organizing plantation drives.')
    make_app(1,10,'pending', 'Would love to help with the cleanup.')
    make_app(2,3, 'accepted', 'I can teach digital skills remotely.')
    make_app(2,15,'pending', 'Comfortable with data entry and spreadsheets.')
    make_app(3,4, 'pending', 'Healthcare background, happy to assist.')
    make_app(4,7, 'accepted', 'I can mentor students online.')
    make_app(5,6, 'pending', 'I enjoy working with children.')
    make_app(6,11,'accepted', 'Experienced in event coordination.')
    make_app(7,9, 'pending', 'I can design campaign posts.')
    make_app(8,0, 'pending', 'Excited to volunteer for the environment.')
    make_app(9,11,'pending', 'I can help with fundraising outreach.')
    make_app(10,4,'accepted','Ready to support the health camp.')
    make_app(11,9,'accepted','I can handle the social media campaign.')
    make_app(12,13,'pending','I enjoy storytelling for kids.')
    make_app(13,17,'accepted','I can assist with first aid training.')

    # Tasks
    db.add(Task(ngo_id=ngo_users[3][1].id, volunteer_id=vol_profiles[0][1].id, opportunity_id=opp_objs[6].id, title="Prepare lesson plan for weekend class", description="Create a simple math lesson plan for grades 3-4.", priority="high", status=TaskStatus.in_progress, due_date=today+timedelta(days=2)))
    db.add(Task(ngo_id=ngo_users[3][1].id, volunteer_id=vol_profiles[0][1].id, opportunity_id=opp_objs[6].id, title="Collect teaching materials", description="Gather worksheets and stationery.", priority="medium", status=TaskStatus.pending, due_date=today+timedelta(days=5)))
    db.add(Task(ngo_id=ngo_users[0][1].id, volunteer_id=vol_profiles[1][1].id, opportunity_id=opp_objs[0].id, title="Confirm sapling count", description="Coordinate with nursery for 100 saplings.", priority="high", status=TaskStatus.completed, due_date=today-timedelta(days=1), completion_notes="Confirmed 120 saplings."))

    # Events
    ev1 = Event(opportunity_id=opp_objs[0].id, ngo_id=ngo_users[0][1].id, title="Tree Plantation Drive", description="Main plantation event", event_date=opp_objs[0].start_date, start_time=time(8,0), end_time=time(12,0), location="City Park, New Delhi")
    ev2 = Event(opportunity_id=opp_objs[6].id, ngo_id=ngo_users[3][1].id, title="Weekend Teaching Session", description="Math & English class", event_date=today+timedelta(days=6- today.weekday() if today.weekday()<=5 else 7), start_time=time(10,0), end_time=time(13,0), location="Bright Minds Center, Chennai")
    db.add(ev1); db.add(ev2); db.flush()
    db.add(EventAssignment(event_id=ev1.id, volunteer_id=vol_profiles[1][1].id, status="assigned"))
    db.add(EventAssignment(event_id=ev2.id, volunteer_id=vol_profiles[0][1].id, status="assigned"))

    # Participation records + hours
    db.add(ParticipationRecord(volunteer_id=vol_profiles[0][1].id, opportunity_id=opp_objs[6].id, ngo_id=ngo_users[3][1].id, hours=4, date=today-timedelta(days=10), status="completed", notes="Taught math basics."))
    db.add(ParticipationRecord(volunteer_id=vol_profiles[0][1].id, opportunity_id=opp_objs[6].id, ngo_id=ngo_users[3][1].id, hours=4, date=today-timedelta(days=3), status="completed", notes="Reading session."))
    db.add(ParticipationRecord(volunteer_id=vol_profiles[1][1].id, opportunity_id=opp_objs[0].id, ngo_id=ngo_users[0][1].id, hours=5, date=today-timedelta(days=20), status="completed", notes="Plantation drive."))
    db.add(ParticipationRecord(volunteer_id=vol_profiles[10][1].id, opportunity_id=opp_objs[4].id, ngo_id=ngo_users[2][1].id, hours=6, date=today-timedelta(days=15), status="completed"))
    vol_profiles[0][1].total_hours = 8
    vol_profiles[1][1].total_hours = 5
    vol_profiles[10][1].total_hours = 6

    # Achievements for demo volunteer
    db.add(VolunteerAchievement(volunteer_id=vol_profiles[0][1].id, achievement_id=ach_objs["first_activity"].id))
    db.add(VolunteerAchievement(volunteer_id=vol_profiles[1][1].id, achievement_id=ach_objs["first_activity"].id))
    db.add(VolunteerAchievement(volunteer_id=vol_profiles[10][1].id, achievement_id=ach_objs["first_activity"].id))

    # Notifications
    db.add(Notification(user_id=vol_profiles[0][0].id, type="recommendation", title="New opportunities for you", message="We found new opportunities that match your teaching skills. Check your recommendations!", link="/volunteer/opportunities"))
    db.add(Notification(user_id=vol_profiles[0][0].id, type="application_accepted", title="Application accepted", message="Your application for 'Weekend Teaching Volunteers' was accepted.", link="/volunteer/applications"))
    db.add(Notification(user_id=ngo_users[0][0].id, type="application_submitted", title="New application", message="A volunteer applied for Community Tree Plantation Drive.", link="/ngo/applications"))

    # Feedback
    db.add(Feedback(from_user_id=ngo_users[3][0].id, to_user_id=vol_profiles[0][0].id, opportunity_id=opp_objs[6].id, rating=5, comment="Very dedicated and great with kids."))

    db.commit()

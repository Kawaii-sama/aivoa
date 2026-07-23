"""
Seeds the database with realistic sample pharmaceutical complaints for demo purposes.
Run with: python seed_data.py
"""
from app.database import SessionLocal, Base, engine
from app import models
from app.routers.complaints import _gen_reference_no

Base.metadata.create_all(bind=engine)

SAMPLE_COMPLAINTS = [
    {
        "product_name": "Metformin HCl 500mg Tablets",
        "batch_lot_no": "MET-2026-0114",
        "reporter_name": "Sunrise Pharmacy Distributors",
        "reporter_contact": "qa@sunrisepharma-dist.com",
        "source_channel": "email",
        "description": (
            "Customer reports that tablets from batch MET-2026-0114 show visible black "
            "specks embedded in approximately 1 in every 50 tablets inspected in a "
            "sample bottle of 100. No odor abnormality noted. Patient has not consumed "
            "the affected tablets and is requesting a replacement."
        ),
    },
    {
        "product_name": "Azithromycin 250mg Capsules",
        "batch_lot_no": "AZI-2025-0987",
        "reporter_name": "Dr. Meera Nair",
        "reporter_contact": "meera.nair@clinicmail.com",
        "source_channel": "portal",
        "description": (
            "A patient developed a severe rash and difficulty breathing within an hour "
            "of taking the first dose from batch AZI-2025-0987. Patient was taken to "
            "the ER. Physician is reporting this as a suspected adverse drug reaction "
            "and is requesting urgent investigation."
        ),
    },
    {
        "product_name": "Paracetamol 650mg Tablets",
        "batch_lot_no": "PCM-2026-0033",
        "reporter_name": "MedPlus Retail Chain",
        "reporter_contact": "complaints@medplusretail.in",
        "source_channel": "upload",
        "description": (
            "Blister pack labeling for batch PCM-2026-0033 shows the expiry date "
            "printed as 13/2027, which is not a valid month. Product itself appears "
            "physically fine. Store has pulled remaining stock pending clarification."
        ),
    },
    {
        "product_name": "Metformin HCl 500mg Tablets",
        "batch_lot_no": "MET-2026-0114",
        "reporter_name": "Green Valley Pharmacy",
        "reporter_contact": "orders@greenvalleyrx.com",
        "source_channel": "email",
        "description": (
            "We also received a complaint from a customer about dark spots on tablets "
            "from batch MET-2026-0114, same lot as reported earlier this week. "
            "Requesting confirmation on whether this is a known issue."
        ),
    },
    {
        "product_name": "Insulin Glargine Injection",
        "batch_lot_no": "INS-2025-0456",
        "reporter_name": "City Hospital Pharmacy",
        "reporter_contact": "pharmacy@cityhospital.org",
        "source_channel": "manual",
        "description": (
            "Cold chain excursion suspected: delivery of batch INS-2025-0456 arrived "
            "with the shipment temperature logger showing excursions above 8°C for "
            "over 6 hours during transit. Vials appear visually normal but hospital is "
            "declining to administer pending stability assessment."
        ),
    },
    {
        "product_name": "Vitamin D3 60000 IU Sachets",
        "batch_lot_no": "VTD-2026-0201",
        "reporter_name": "Anonymous Consumer",
        "reporter_contact": "not provided",
        "source_channel": "portal",
        "description": (
            "Sachet felt lighter than usual and the powder had an unusual clumping "
            "texture. No further details provided by the consumer."
        ),
    },
]


def run():
    db = SessionLocal()
    try:
        existing_count = db.query(models.Complaint).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} complaints. Skipping seed.")
            return

        for item in SAMPLE_COMPLAINTS:
            complaint = models.Complaint(
                reference_no=_gen_reference_no(),
                status=models.ComplaintStatus.NEW,
                **item,
            )
            db.add(complaint)
        db.commit()
        print(f"Seeded {len(SAMPLE_COMPLAINTS)} sample complaints.")
    finally:
        db.close()


if __name__ == "__main__":
    run()

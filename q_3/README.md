@cache(namespace="customers", expire=1800, key_builder=lambda *args, **kwargs: f"customer:{kwargs['customer_id']}")
async def get_customer_profile(customer_id: int, db: Session = Depends(get_db)):
    # Customer profile with personalized data
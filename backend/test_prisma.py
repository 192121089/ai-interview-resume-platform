# test_prisma.py
from prisma import Prisma
import asyncio

async def main():
    print("Starting Prisma test...")
    db = Prisma()
    try:
        await db.connect()
        print("Connected to DB")

        # Create a user
        user = await db.user.create(
            data={
                "email": "test@example.com",
                "name": "Test User"
            }
        )
        print("User created:", user)

        # List all users
        all_users = await db.user.find_many()
        print("All users in DB:", all_users)

    except Exception as e:
        print("Error:", e)
    finally:
        await db.disconnect()
        print("Disconnected from DB")

asyncio.run(main())

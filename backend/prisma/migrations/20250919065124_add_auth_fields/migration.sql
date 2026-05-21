-- AlterTable
ALTER TABLE "User" ADD COLUMN     "hashedPassword" TEXT,
ADD COLUMN     "isActive" BOOLEAN NOT NULL DEFAULT true;

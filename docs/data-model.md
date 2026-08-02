# Data Model

Ana modeller: `User`, `UserPrivacySettings`, `Mosque`, `CheckIn`, `Group`, `GroupMembership`, `PrayerInvitation`, `PrayerInvitationRecipient`, `Notification`.

ER ozeti:

```mermaid
erDiagram
  User ||--|| UserPrivacySettings : has
  User ||--o{ CheckIn : creates
  Mosque ||--o{ CheckIn : receives
  User ||--o{ Group : owns
  Group ||--o{ GroupMembership : has
  User ||--o{ GroupMembership : joins
  Group ||--o{ PrayerInvitation : contains
  PrayerInvitation ||--o{ PrayerInvitationRecipient : targets
  User ||--o{ Notification : receives
```

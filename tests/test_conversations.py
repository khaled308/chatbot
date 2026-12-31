from models import Message, MessageRole


def test_conversation_list_carries_timestamps_and_the_last_message(
    client, db, auth_headers, conversation
):
    db.add_all(
        [
            Message(conversation_id=conversation.id, role=MessageRole.USER, content="first"),
            Message(conversation_id=conversation.id, role=MessageRole.ASSISTANT, content="last reply"),
        ]
    )
    db.commit()

    response = client.get(
        "/conversations", params={"limit": 10, "sorted_by": "updated_at"}, headers=auth_headers
    )

    assert response.status_code == 200
    [item] = response.json()
    assert item["title"] == "Docker setup"
    assert item["preview"] == "last reply"
    assert item["created_at"] and item["updated_at"]


def test_conversation_without_messages_has_no_preview(client, auth_headers, conversation):
    response = client.get("/conversations", headers=auth_headers)

    [item] = response.json()
    assert item["preview"] is None


def test_a_user_only_sees_their_own_conversations(client, db, auth_headers, conversation, other_user):
    from models import Conversation

    db.add(Conversation(title="Not yours", user_id=other_user.id))
    db.commit()

    response = client.get("/conversations", headers=auth_headers)

    assert [item["title"] for item in response.json()] == ["Docker setup"]

"""Offline check of the LiveKit voice agent (FIX-17): no LiveKit server, no speech, no keys.

It hands the agent a heard question the way LiveKit does at the end of a spoken turn (on_user_turn_completed)
and checks that the question is answered by handle(), the same function behind /ask, sent to the page on the
"lanesure.answer" topic, and that no model reply follows (StopResponse).
Run:  python eval/voice_test.py
"""
import asyncio
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lanesure", os.path.join(HERE, "..", "app", "app.py"))
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)

from livekit.agents import ChatContext, ChatMessage, StopResponse  # noqa: E402


class FakeParticipant:
    def __init__(self):
        self.sent = []

    async def send_text(self, text, topic="", **kw):
        self.sent.append((topic, json.loads(text)))


class FakeRoom:
    name = "lanesure-test"

    def __init__(self):
        self.local_participant = FakeParticipant()


async def main():
    app.build_voice_server()
    Agent = app.build_voice_server.agent_class
    cases = [("customer", "CU-11971", "What is the status of my claim CL-26-0001231?"),
             ("customer", "CU-11971", "hi"),
             ("claims_manager", "C-1004", "How much will LaneSure pay on claim CL-26-0001231?")]
    ok = 0
    for role, uid, q in cases:
        room = FakeRoom()
        agent = Agent({"id": uid, "role": role}, room, speaks=False)
        stopped = False
        try:
            await agent.on_user_turn_completed(ChatContext.empty(), ChatMessage(role="user", content=[q]))
        except StopResponse:
            stopped = True
        sent = room.local_participant.sent
        want = app.handle(q, {"id": uid, "role": role}, room.name)
        good = stopped and len(sent) == 1 and sent[0][0] == "lanesure.answer" and sent[0][1]["answer"] == want["answer"]
        ok += good
        print("PASS" if good else "FAIL", role, "|", q, "|", (sent[0][1]["answer"][:90] if sent else "nothing sent"))
    print(f"{ok} of {len(cases)} voice turns answered by the same logic as /ask")
    return ok == len(cases)


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)

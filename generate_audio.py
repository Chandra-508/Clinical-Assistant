
import pyttsx3
import os

os.makedirs("sample_audio", exist_ok=True)

engine = pyttsx3.init()

engine.setProperty("rate", 145)
engine.setProperty("volume", 1.0)

transcripts = {
    "consultation_01": """
    Doctor: Good morning. What brings you here today?
    Patient: I have been having fever and headache
    for the last three days.
    Doctor: Do you have any other symptoms?
    Patient: I feel tired and have body pain.
    Doctor: Have you measured your temperature?
    Patient: Yes, yesterday it was 101 degrees Fahrenheit.
    Doctor: Have you taken any medication?
    Patient: I took paracetamol yesterday.
    Doctor: Do you have any known medical conditions?
    Patient: No, I don't have any major medical conditions.
    Doctor: Do you have any drug allergies?
    Patient: No known drug allergies.
    """,

    "consultation_02": """
    Doctor: What problem are you experiencing?
    Patient: I have had a cough and sore throat
    for about five days.
    Doctor: Is the cough dry?
    Patient: Yes, it is mostly a dry cough.
    Doctor: Do you have a fever?
    Patient: I had a mild fever two days ago.
    Doctor: Do you have asthma?
    Patient: I had asthma when I was younger.
    Doctor: Are you taking medication?
    Patient: I occasionally use an inhaler.
    Doctor: Do you have allergies?
    Patient: I am allergic to a particular antibiotic,
    but I don't remember its name.
    """,

    "consultation_03": """
    Doctor: Are you here for your regular follow-up?
    Patient: Yes, doctor. I have come for my diabetes follow-up.
    Doctor: How have you been feeling recently?
    Patient: I sometimes feel tired in the afternoon.
    Doctor: Have you monitored your blood sugar?
    Patient: Yes, yesterday my fasting blood sugar
    was 145 milligrams per deciliter.
    Doctor: Are you taking diabetes medication?
    Patient: Yes, I take metformin.
    Doctor: Have you missed any doses?
    Patient: I missed two doses last week.
    Doctor: Do you have other medical conditions?
    Patient: I also have high blood pressure.
    """
}

for filename, text in transcripts.items():

    output_path = os.path.join(
        "sample_audio",
        filename + ".wav"
    )

    engine.save_to_file(
        text,
        output_path
    )

engine.runAndWait()
engine.stop()

print("All sample audio files generated!")
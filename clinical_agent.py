
import json
import ollama

from prompts import CLINICAL_PROMPT


class ClinicalAgent:

    def __init__(self, model="llama3.2:3b"):
        self.model = model

    def analyze_conversation(self, transcript):

        prompt = CLINICAL_PROMPT.replace(
            "{transcript}",
            transcript
        )

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            format="json",
            options={
                "temperature": 0,
                "num_predict": 4096
            }
        )

        output = response["message"]["content"]

        print("\n===== RAW MODEL OUTPUT =====")
        print(output)
        print("============================")

        return self.extract_json(output)

    def extract_json(self, text):

        try:
            result = json.loads(text)

            if not isinstance(result, dict):
                raise ValueError("Expected a JSON object")

            required_keys = [
                "patient_information",
                "chief_complaints",
                "history_of_present_illness",
                "symptoms",
                "medical_history",
                "medications_mentioned",
                "allergies",
                "clinical_findings",
                "preliminary_diagnostic_considerations",
                "investigations_mentioned",
                "follow_up_points",
                "information_requiring_clarification"
            ]

            for key in required_keys:
                if key not in result:
                    raise ValueError(
                        f"Missing required field: {key}"
                    )

            return result

        except json.JSONDecodeError as e:
            raise ValueError(
                f"Invalid JSON returned by Ollama: {e}"
            )

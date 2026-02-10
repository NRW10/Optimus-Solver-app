from langchain_openai import ChatOpenAI
import os
import json


DEFAULT_LLM_MODEL = os.environ.get("LLM_MODEL", "llama-3.3-70b-versatile")


TOGETHER_MODELS = {
    "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
    "meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo",
}


def get_chat_llm(model=None, temperature=None):
    model = model or DEFAULT_LLM_MODEL

    kwargs = {"model": model}
    if temperature is not None:
        kwargs["temperature"] = temperature

    if model in TOGETHER_MODELS:
        together_api_key = os.environ.get("TOGETHER_API_KEY")
        if not together_api_key:
            raise ValueError("TOGETHER_API_KEY is not set")
        kwargs["base_url"] = "https://api.together.xyz/v1"
        kwargs["api_key"] = together_api_key
        return ChatOpenAI(**kwargs)

    if model.startswith("gpt-") or model.startswith("o1"):
        return ChatOpenAI(**kwargs)

    groq_api_key = os.environ.get("GROQ_API_KEY")
    if not groq_api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. Set it in your environment or .env file."
        )

    kwargs["base_url"] = "https://api.groq.com/openai/v1"
    kwargs["api_key"] = groq_api_key
    return ChatOpenAI(**kwargs)


class StructuredLLM:

    def __init__(
        self,
        schema,
        llm,
        structuring_model=None,
    ):
        self.schema = schema
        self.structuring_model = structuring_model or DEFAULT_LLM_MODEL
        self.schema_json = json.dumps(schema.schema(), indent=2)
        self.llm = llm
        self.structured_llm = get_chat_llm(
            model=self.structuring_model
        ).with_structured_output(schema)

    def invoke(self, prompt):
        full_prompt = (
            prompt
            + "\n\n Your response must be in JSON format compatible with the following python object class schema:"
            + self.schema_json
        )

        print("full_prompt", full_prompt)

        initial_response = self.llm.invoke(full_prompt).content

        print("\n\n\ninitial_response", initial_response)

        structuring_prompt = "Given the following data, format it with the given response format: {initial_response}".format(
            initial_response=initial_response
        )

        print("structuring_prompt", structuring_prompt)

        structured_response = self.structured_llm.invoke(structuring_prompt)
        print("structured_response", structured_response)
        return structured_response


def get_structured_llm(schema, model=None):
    model = model or DEFAULT_LLM_MODEL

    if model in ["o1-mini", "o1-preview"]:
        llm = get_chat_llm(model=model, temperature=1.0)
        return StructuredLLM(schema, llm, structuring_model=DEFAULT_LLM_MODEL)

    if model in TOGETHER_MODELS:
        llm = get_chat_llm(model=model)
        return StructuredLLM(schema, llm, structuring_model=DEFAULT_LLM_MODEL)

    return get_chat_llm(model=model).with_structured_output(schema)

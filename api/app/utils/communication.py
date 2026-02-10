import traceback
from flask import current_app
from google.cloud import firestore


def get_llm_response(prompt, model=None):
    client = current_app.clients["llm_client"]
    selected_model = model or current_app.clients.get(
        "llm_model", "llama-3.3-70b-versatile"
    )
    completion = client.chat.completions.create(
        model=selected_model,
        messages=[
            {"role": "user", "content": prompt},
        ],
    )
    output = completion.choices[0].message.content
    return output


def process_with_retries(app_context, request_id, count, func, *args, **kwargs):
    # create a new task in the database
    app_context.push()
    db = current_app.clients["firestore_client"]
    db.collection("tasks").document(request_id).set(
        {
            "status": "processing",
            "errors": [],
            "result": None,
            "lastUpdated": firestore.SERVER_TIMESTAMP,
        }
    )
    errs = []
    while count > 0:
        try:
            res = func(*args, **kwargs)
            break
        except Exception as e:
            full_err = traceback.format_exc()
            full_err += "\n" + str(e)
            errs.append(full_err)
            print(e)
            count -= 1
    if count == 0:
        db.collection("tasks").document(request_id).update(
            {
                "status": "failed",
                "errors": errs,
                "lastUpdated": firestore.SERVER_TIMESTAMP,
            }
        )
    else:
        db.collection("tasks").document(request_id).update(
            {
                "status": "done",
                "errors": errs,
                "result": res,
                "lastUpdated": firestore.SERVER_TIMESTAMP,
            }
        )

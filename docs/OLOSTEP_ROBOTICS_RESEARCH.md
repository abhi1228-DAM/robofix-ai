# Olostep Robotics Web Research

RoboFix Edge 2.0 includes an optional Streamlit page that uses Olostep's
Answers API to research ROS 2, Gazebo Fortress, SLAM Toolbox and Nav2 questions.
It can attach diagnostic and telemetry data already collected in the current
Streamlit session. The app displays the structured answer and the HTTPS source
URLs returned by Olostep.

## Safety and scope

- Research only: this feature does not execute terminal commands, publish ROS
  messages, send navigation goals, or change simulation settings.
- Supplied diagnostics and logs are treated as untrusted data.
- The request asks Olostep to distinguish documented findings from hypotheses
  and recommend read-only checks only.
- A web answer is not proof of a root cause, a validated repair, or safe robot
  operation. Review sources and verify recommendations independently.
- Do not place an API key in source code, a README, a commit, or a chat message.

## Account and API setup

**Important eligibility ambiguity:** Olostep's Terms are internally inconsistent.
Section 4 says users must be at least 18 (or the local age of majority), while
Section 7.1 says users aged 13 or older may use the service with express parent
or guardian permission. Because these clauses conflict, do not register, redeem
credits, create an API key or make API requests as a minor until Olostep confirms
the applicable eligibility rule in writing and a parent or guardian has given
express permission. Do not bypass account eligibility or consent rules. The
[Olostep Privacy Policy](https://www.olostep.com/privacy-policy) also says the
services are not directed to people under 18 and that Olostep does not knowingly
collect personal data from people under 18. This adds to the ambiguity; wait for
written clarification rather than assuming the guardian clause alone resolves it.

Only after Olostep has confirmed eligibility in writing and a parent or guardian
has given express permission, set the explicit eligibility gate and API key in
the local shell before starting Streamlit:

```bash
export OLOSTEP_ELIGIBILITY_CONFIRMED="true"
export OLOSTEP_API_KEY="your-key"
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8765
```

The app requires both the private API key and the explicit eligibility gate.
Do not set the gate until the conditions above are satisfied. The key is read
from the environment or Streamlit secrets. The app does not write it to the
repository. Never commit `.streamlit/secrets.toml` or a real credential.

The Homingo page lists 5,000 Olostep credits for each participant. Olostep's
Answers documentation currently lists 20 credits per request, equivalent to
about 250 requests at that published rate. Provider pricing can change; check
the account's current balance and pricing before use. The feature makes one
request at a time and does not automatically retry failed calls.

## Use it

1. Start RoboFix Edge 2.0 as usual.
2. Open **90 Olostep Robotics Research** in Streamlit's page navigation.
3. Enter one focused ROS 2, Gazebo, SLAM or Nav2 question.
4. Optionally attach diagnostics and telemetry already collected in the app
   session.
5. Select **Research with Olostep** and review the answer and source links.

Example questions:

- Which lifecycle transitions are required before Nav2 nodes can accept goals?
- What TF frames and scan settings should be checked when SLAM Toolbox does
  not publish a usable map?
- How can a ROS 2 developer check whether a topic is publishing at its expected
  rate without changing the running system?

## Run tests

From the repository root:

```bash
python -m unittest tests.test_olostep_research -v
```

The tests mock the HTTP request; they do not require an Olostep account or
consume credits.

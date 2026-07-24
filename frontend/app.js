const askButton = document.getElementById("askButton");
const questionInput = document.getElementById("question");
const answerDiv = document.getElementById("answer");

askButton.addEventListener("click", async () => {
    const question = questionInput.value.trim();

    // Don't send an empty question
    if (!question) {
        answerDiv.innerText = "Please enter a weather question.";
        return;
    }

    // Show loader
    answerDiv.innerHTML = `
        <div class="loader-container">
            <div class="spinner"></div>
            <span>Checking the weather...</span>
        </div>
    `;

    // Prevent multiple clicks while waiting
    askButton.disabled = true;

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/api/weather",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    question: question
                })
            }
        );

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        // This replaces the loader with the answer
        answerDiv.innerText = data.answer;

    } catch (error) {
        console.error("Weather API error:", error);

        // This replaces the loader with an error
        answerDiv.innerText =
            "Sorry, I couldn't get the weather information. Please try again.";

    } finally {
        // Always re-enable the button
        askButton.disabled = false;
    }
});
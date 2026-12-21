import { sendChatMessage } from "./backendApi.js";
import { createSpotifyPlaylist } from "./playlists.js";
const chatMessages = document.getElementById("chatMessages");
const userInput = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");


// =====================================
// EVENT LISTENERS
// =====================================

sendButton.addEventListener("click", sendMessage);
userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        if (!sendButton.disabled) {
            sendMessage();
        }
    }
});
//Playlist data
let selectedPlaylistData = null;

window.addEventListener("playlistDataLoaded", event => {
    selectedPlaylistData = event.detail;
});
window.addEventListener("playlistDisconnected", () => {
    selectedPlaylistData = null;
});
// =====================================
// SEND MESSAGE
// =====================================
async function sendMessage() {
    const userMessage = userInput.value.trim();

    if (userMessage === "" || sendButton.disabled) {
        return;
    }

    addMessage(userMessage, "user");
    userInput.value = "";
    sendButton.disabled = true;

    try {
        const response = await sendChatMessage(
            userMessage,
            selectedPlaylistData
        );

        addMessage(response.reply, "assistant");

        // Check this only after receiving the response
        if (response.playlist_proposal) {
            addPlaylistProposal(
                response.playlist_proposal
            );
        }

    } catch (error) {
        console.error("Chat error:", error);

        addMessage(
            `Sorry, something went wrong: ${error.message}`,
            "assistant"
        );
    } finally {
        sendButton.disabled = false;
    }
}
function addPlaylistProposal(proposal) {
    const card = document.createElement("div");
    card.classList.add("message", "assistant");

    const title = document.createElement("strong");
    title.textContent = proposal.name;

    const count = document.createElement("p");
    count.textContent =
        `${proposal.track_uris.length} songs`;

    const createButton = document.createElement("button");
    createButton.type = "button";
    createButton.textContent = "Create playlist";

    createButton.addEventListener("click", async () => {
        createButton.disabled = true;
        createButton.textContent = "Creating...";

        try {
            const playlist = await createSpotifyPlaylist(
                proposal.name,
                proposal.track_uris
            );

            createButton.remove();

            const link = document.createElement("a");
            link.href = playlist.external_urls.spotify;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "Open on Spotify";

            card.appendChild(link);

        } catch (error) {
            console.error(error);
            createButton.disabled = false;
            createButton.textContent = "Try again";
        }
    });

    card.append(title, count, createButton);
    chatMessages.appendChild(card);
}
// =====================================
// DISPLAY MESSAGE
// =====================================

function addMessage(message, sender) {
    const messageElement = document.createElement("div");
    messageElement.classList.add("message", sender);
    messageElement.textContent = message;
    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
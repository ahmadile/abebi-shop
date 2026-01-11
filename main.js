// Importe le CSS pour que Vite/Tailwind puisse le traiter
import './src/style.css';

// --- Configuration ---
const API_BASE_URL = 'http://localhost:8000'; // L'URL de notre backend FastAPI

// --- Sélection des éléments du DOM ---
const startButton = document.getElementById('start-button');
const stopButton = document.getElementById('stop-button');
const statusIndicator = document.getElementById('status-indicator');
const statusText = document.getElementById('status-text');
const logsContainer = document.getElementById('logs-container');

// --- Fonctions ---

/**
 * Ajoute un message au conteneur de logs.
 * @param {string} message Le message à logger.
 * @param {string} type Le type de log ('info', 'error', 'success').
 */
function addLog(message, type = 'info') {
    const logEntry = document.createElement('p');
    const timestamp = new Date().toLocaleTimeString();
    
    let colorClass = 'text-gray-400';
    if (type === 'success') colorClass = 'text-green-400';
    if (type === 'error') colorClass = 'text-red-400';

    logEntry.innerHTML = `<span class="text-gray-500">[${timestamp}]</span> <span class="${colorClass}">> ${message}</span>`;
    logsContainer.appendChild(logEntry);
    // Fait défiler automatiquement vers le bas
    logsContainer.scrollTop = logsContainer.scrollHeight;
}

/**
 * Met à jour l'indicateur de statut visuel.
 * @param {boolean} isRunning L'état actuel du bot.
 */
function updateStatusUI(isRunning) {
    if (isRunning) {
        statusIndicator.classList.remove('bg-gray-400', 'bg-red-500');
        statusIndicator.classList.add('bg-green-500');
        statusText.textContent = 'En cours';
    } else {
        statusIndicator.classList.remove('bg-green-500');
        statusIndicator.classList.add('bg-red-500');
        statusText.textContent = 'Arrêté';
    }
}

/**
 * Interroge l'API pour obtenir le statut du bot et met à jour l'interface.
 */
async function checkBotStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/status`);
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        const data = await response.json();
        updateStatusUI(data.bot_running);
    } catch (error) {
        // Si le backend n'est pas joignable, on considère le bot comme arrêté
        updateStatusUI(false);
        console.error("Impossible de vérifier le statut du bot:", error);
    }
}

// --- Écouteurs d'événements ---

// Clic sur le bouton Démarrer
startButton.addEventListener('click', async () => {
    addLog('Tentative de démarrage du bot...');
    try {
        const response = await fetch(`${API_BASE_URL}/start-bot`);
        const data = await response.json();
        if (response.ok) {
            addLog(data.status, 'success');
            updateStatusUI(true);
        } else {
            throw new Error(data.detail || 'Erreur inconnue');
        }
    } catch (error) {
        addLog(`Erreur lors du démarrage du bot: ${error.message}`, 'error');
        updateStatusUI(false);
    }
});

// Clic sur le bouton Arrêter
stopButton.addEventListener('click', async () => {
    addLog('Tentative d\'arrêt du bot...');
    try {
        const response = await fetch(`${API_BASE_URL}/stop-bot`);
        const data = await response.json();
        if (response.ok) {
            addLog(data.status, 'success');
            updateStatusUI(false);
        } else {
            throw new Error(data.detail || 'Erreur inconnue');
        }
    } catch (error) {
        addLog(`Erreur lors de l'arrêt du bot: ${error.message}`, 'error');
    }
});

// --- Initialisation ---

// Vérifie le statut du bot toutes les 5 secondes
setInterval(checkBotStatus, 5000);

// Vérification initiale au chargement de la page
document.addEventListener('DOMContentLoaded', () => {
    addLog('Interface initialisée. Prête à communiquer avec le backend.');
    checkBotStatus();
});

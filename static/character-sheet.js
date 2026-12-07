const sheet = document.querySelector("#character-form");
const storageStatus = document.querySelector("#sheet-storage-status");
const saveButton = document.querySelector('[form="character-form"]');
const browserFields = [...sheet.querySelectorAll("[data-browser-field]")];
const { playerId, characterId } = sheet.dataset;
const classSelect = sheet.querySelector("#class_id");
const subclassSelect = sheet.querySelector("#subclass_id");
const subclassGroups = subclassSelect.querySelectorAll("optgroup");

function filterSubclasses() {
    for (const group of subclassGroups) {
        const matchesClass = group.dataset.classId === classSelect.value;
        group.hidden = !matchesClass;
        group.disabled = !matchesClass;
    }
}

const selectedGroup = subclassSelect.selectedOptions[0]?.closest("optgroup");
if (selectedGroup) {
    classSelect.value = selectedGroup.dataset.classId;
}
classSelect.closest("li").hidden = false;
classSelect.disabled = false;
filterSubclasses();

classSelect.addEventListener("change", () => {
    subclassSelect.value = "";
    filterSubclasses();
});

function fieldKey(id, field) {
    return `character-sheet:${playerId}:${id}:${field.name}`;
}

function storeField(id, field) {
    const value = field.type === "checkbox" ? String(field.checked) : field.value;
    localStorage.setItem(fieldKey(id, field), value);
}

function showSheetError(message) {
    storageStatus.textContent = message;
    storageStatus.hidden = false;
}

function showStorageError() {
    showSheetError("Your browser could not save the extra fields. Account fields can still be saved.");
}

if (characterId) {
    try {
        for (const field of browserFields) {
            const savedValue = localStorage.getItem(fieldKey(characterId, field));
            if (savedValue === null) continue;

            if (field.type === "checkbox") {
                field.checked = savedValue === "true";
            } else {
                field.value = savedValue;
            }
        }
    } catch {
        showStorageError();
    }

    sheet.addEventListener("input", (event) => {
        const field = event.target;
        if (!field.hasAttribute("data-browser-field")) return;

        try {
            storeField(characterId, field);
        } catch {
            showStorageError();
        }
    });
}

sheet.addEventListener("formdata", (event) => {
    for (const field of browserFields) {
        event.formData.delete(field.name);
    }
});

if (!characterId) {
    sheet.addEventListener("submit", async (event) => {
        event.preventDefault();
        saveButton.disabled = true;

        try {
            const response = await fetch(sheet.action, {
                method: "POST",
                body: new FormData(sheet),
            });
            const destination = new URL(response.url);
            const newId = destination.pathname.match(/\/characters\/(\d+)$/)?.[1];

            if (!response.ok || !response.redirected || !newId || destination.searchParams.get("saved") !== "1") {
                const page = new DOMParser().parseFromString(await response.text(), "text/html");
                showSheetError(page.querySelector('[role="alert"]:not([hidden])')?.textContent
                    || "Could not confirm the save. Check My Characters before trying again.");
                return;
            }

            try {
                for (const field of browserFields) {
                    storeField(newId, field);
                }
            } catch {
                destination.hash = "browser-storage-error";
            }

            location.assign(destination.href);
        } catch {
            showSheetError("Could not confirm the save. Check My Characters before trying again.");
        } finally {
            saveButton.disabled = false;
        }
    });
}

if (location.hash === "#browser-storage-error") {
    showStorageError();
}

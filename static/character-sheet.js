const sheet = document.querySelector("#character-form");

if (sheet) {
    const storageStatus = document.querySelector("#sheet-storage-status");
    const browserFields = [...sheet.querySelectorAll("[data-browser-field]")];
    const { playerId, characterId } = sheet.dataset;
    const classSelect = sheet.querySelector("#class_id");
    const subclassSelect = sheet.querySelector("#subclass_id");

    function fieldKey(id, field) {
        return `character-sheet:${playerId}:${id}:${field.name}`;
    }

    function showStorageError() {
        storageStatus.textContent = "Your browser could not save extra character fields.";
        storageStatus.hidden = false;
    }

    function storeField(id, field) {
        const value = field.type === "checkbox" ? String(field.checked) : field.value;
        localStorage.setItem(fieldKey(id, field), value);
    }

    for (const field of browserFields) {
        if (characterId) {
            try {
                let savedValue = localStorage.getItem(fieldKey(characterId, field));
                if (savedValue === null) {
                    savedValue = localStorage.getItem(fieldKey("pending", field));
                    if (savedValue !== null) {
                        storeField(characterId, {
                            type: field.type,
                            checked: savedValue === "true",
                            value: savedValue,
                            name: field.name,
                        });
                        localStorage.removeItem(fieldKey("pending", field));
                    }
                }
                if (savedValue !== null) {
                    field[field.type === "checkbox" ? "checked" : "value"] =
                        field.type === "checkbox" ? savedValue === "true" : savedValue;
                }
            } catch {
                showStorageError();
            }
        }
    }

    if (characterId) {
        sheet.addEventListener("input", (event) => {
            if (!event.target.hasAttribute("data-browser-field")) return;
            try {
                storeField(characterId, event.target);
            } catch {
                showStorageError();
            }
        });
    }

    sheet.addEventListener("submit", () => {
        if (characterId) return;
        try {
            for (const field of browserFields) {
                storeField("pending", field);
            }
        } catch {
            showStorageError();
        }
    });

    if (!characterId) {
        try {
            for (const field of browserFields) {
                const savedValue = localStorage.getItem(fieldKey("pending", field));
                if (savedValue !== null) {
                    field[field.type === "checkbox" ? "checked" : "value"] =
                        field.type === "checkbox" ? savedValue === "true" : savedValue;
                }
            }
        } catch {
            showStorageError();
        }
    }

    sheet.addEventListener("formdata", (event) => {
        for (const field of browserFields) {
            event.formData.delete(field.name);
        }
    });

    const groups = [...subclassSelect.querySelectorAll("optgroup")];

    function filterSubclasses() {
        for (const group of groups) {
            const matches = group.dataset.classId === classSelect.value;
            group.hidden = !matches;
            group.disabled = !matches;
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

    const abilityNames = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"];

    function modifier(score) {
        return Math.floor((Number(score) - 10) / 2);
    }

    function formatModifier(value) {
        return value >= 0 ? `+${value}` : String(value);
    }

    function updateDerivedFields() {
        const values = {};

        for (const ability of abilityNames) {
            const input = sheet.querySelector(`[name="${ability}"]`);
            values[ability] = modifier(input?.value || 10);
        }

        sheet.querySelector('[name="Strengthmod"]').value = formatModifier(values.strength);
        sheet.querySelector('[name="Dexteritymod"]').value = formatModifier(values.dexterity);
        sheet.querySelector('[name="Constitutionmod"]').value = formatModifier(values.constitution);
        sheet.querySelector('[name="Intelligencemod"]').value = formatModifier(values.intelligence);
        sheet.querySelector('[name="Wisdommod"]').value = formatModifier(values.wisdom);
        sheet.querySelector('[name="Charismamod"]').value = formatModifier(values.charisma);

        sheet.querySelector('[name="Strength-save"]').value = formatModifier(values.strength);
        sheet.querySelector('[name="Dexterity-save"]').value = formatModifier(values.dexterity);
        sheet.querySelector('[name="Constitution-save"]').value = formatModifier(values.constitution);
        sheet.querySelector('[name="Wisdom-save"]').value = formatModifier(values.wisdom);
        sheet.querySelector('[name="Intelligence-save"]').value = formatModifier(values.intelligence);
        sheet.querySelector('[name="Charisma-save"]').value = formatModifier(values.charisma);

        sheet.querySelector('[name="passiveperception"]').value = String(10 + values.wisdom);

        for (const skillInput of sheet.querySelectorAll(".skill-modifier")) {
            const ability = skillInput.dataset.ability;
            const checkbox = skillInput.closest("li")?.querySelector('input[type="checkbox"]');
            let value = values[ability] || 0;
            if (checkbox?.checked) value += 2;
            skillInput.value = formatModifier(value);
        }
    }

    for (const ability of abilityNames) {
        sheet.querySelector(`[name="${ability}"]`)?.addEventListener("input", updateDerivedFields);
    }

    updateDerivedFields();
}

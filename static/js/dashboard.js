const statusBox = document.getElementById("status");

function showStatus(message, isError) // shows the status of the document
{
  statusBox.textContent = message;
  statusBox.className = isError ? "status bad" : "status";
}
const filterSelect = document.getElementById("filter");
const emptyMsg = document.getElementById("empty-msg");
const missionItems = document.querySelectorAll("#mission-list li");

function applyFilter() {
  let shown = 0;
  missionItems.forEach(function (item) {
    const visible = filterSelect.value === "all" || item.dataset.type === filterSelect.value;
    item.style.display = visible ? "" : "none";
    if (visible) {
      shown += 1;
    }
  });
  emptyMsg.hidden = shown > 0;
}

filterSelect.addEventListener("change", applyFilter);
applyFilter();

document.querySelectorAll(".photo-form").forEach(function (form) {
  // goes through every form that can import a photo
  const input = form.querySelector('input[type="file"]');
  // goes to the file element of the form
  input.addEventListener("change", function () {

    // when a photo is imported, checks the format of the picture,
    const file = input.files[0];
    if (!file) {
      return;
    }
    if (!file.type.startsWith("image/")) {
      showStatus("The chosen file needs to be an image.", true);
      input.value = "";
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      showStatus("Picture is too heavy (5Mb max.).", true);
      input.value = "";
      return;
    }
    showStatus("Analyzing picture...", false);
    form.submit();
  });
});

document.querySelectorAll(".edit-form").forEach(function (form) {
  // goes through every form that can be edited
  form.addEventListener("submit", function (event) {
    // when a submit is done, prompt for a new goal name, if it's valid, replace it
    const hiddenInput = form.querySelector('input[name="text"]');
    const answer = prompt("New goal name:", hiddenInput.value);
    if (answer === null) {
      event.preventDefault(); //  user cancelled
      return;
    }
    const text = answer.trim();
    if (text.length < 3 || text.length > 60) {
      event.preventDefault();
      showStatus("Has to contain between 3 and 60 characters.", true);
      return;
    }
    hiddenInput.value = text;
  });
});

document.querySelectorAll(".delete-form").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!confirm("Delete this goal?")) { // ask confirmation to delete a form, will be then deleted in python
      event.preventDefault();
    }
  });
});

// 5) Ajouter : validation en direct, envoi seulement si tout est bon

const addForm = document.getElementById("add-form");
const addError = document.getElementById("add-error");
const typeNames = { butts: "Butts", bottles: "Bottles", caps: "Caps", other: "Other" };

addForm.addEventListener("submit", function (event) {
  // checks that everything is valid before adding a form
  const text = document.getElementById("goal-text").value.trim();
  const type = document.getElementById("goal-type").value;
  const quantity = Number(document.getElementById("goal-qty").value);

  let error = "";
  if (text.length < 3 || text.length > 60) {
    error = "Goal has to contain between 3 and 60 characters.";
  } else if (!typeNames[type]) {
    error = "Invalid garbage type";
  } else if (!Number.isInteger(quantity) || quantity < 1 || quantity > 100) {
    error = "Quantity needs to be between 1 and 100.";
  }

  addError.textContent = error;
  if (error !== "") {
    event.preventDefault();
  }
});
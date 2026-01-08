document.addEventListener("DOMContentLoaded", function () {
    renderModules();
    setupVideoTracking();
    selectFirstAvailableUnit(); // Automatically load the first available unit
});


let currentModule = 0, currentSubModule = null, currentUnit = 0;
let completedVideos = new Set(); // Store completed video IDs


function selectFirstAvailableUnit() {
    fetch("/get-video-progress/")
        .then(response => response.json())
        .then(progressData => {
            for (let modIndex = 0; modIndex < modules.length; modIndex++) {
                let module = modules[modIndex];
                if (module.units && module.units.length > 0) {
                    for (let unitIndex = 0; unitIndex < module.units.length; unitIndex++) {
                        let unit = module.units[unitIndex];
                        let unitProgress = progressData[unit.id] || {};
                        if (!unitProgress.is_unit_completed) {
                            currentModule = modIndex;
                            currentSubModule = null;
                            currentUnit = unitIndex;
                            updateVideo();
                            return;
                        }
                    }
                }
                if (module.sub_modules) {
                    for (let subModIndex = 0; subModIndex < module.sub_modules.length; subModIndex++) {
                        let subModule = module.sub_modules[subModIndex];
                        for (let unitIndex = 0; unitIndex < subModule.units.length; unitIndex++) {
                            let unit = subModule.units[unitIndex];
                            let unitProgress = progressData[unit.id] || {};
                            if (!unitProgress.is_unit_completed) {
                                currentModule = modIndex;
                                currentSubModule = subModIndex;
                                currentUnit = unitIndex;
                                updateVideo();
                                return;
                            }
                        }
                    }
                }
            }
        })
        .catch(error => console.error("Error selecting first unit:", error));
}


function renderModules() {
    let container = document.getElementById("modules-container");
    container.innerHTML = ""; // Clear the container first

    if (!modules || !modules.length) {
        container.innerHTML = "<p>No course data available.</p>";
        return;
    }

    fetch("/get-video-progress/")
        .then(response => response.json())
        .then(progressData => {
            let previousModuleCompleted = true; // Track module completion for unlocking

            modules.forEach((mod, modIndex) => {
                let isModuleLocked = modIndex !== 0 && !previousModuleCompleted;
                let moduleHTML = `
                    <div class="module ${isModuleLocked ? 'locked' : ''}" data-module-id="${mod.id}">
                        <div class="module-title" onclick="toggleModule(this)">
                            ${mod.title} ${isModuleLocked ? '<span class="lock-icon">🔒</span>' : '<span>+</span>'}
                        </div>
                        <div class="unit-list" style="display:none;">
                `;

                let allUnitsCompleted = true;
                let previousSubModuleCompleted = true; // Used for unlocking the next submodule

                // Check if the module has submodules
                let hasSubModules = mod.sub_modules && mod.sub_modules.length > 0;

                // Render units of the module (even if submodules exist)
                if (mod.units && mod.units.length > 0) {
                    let previousUnitCompleted = true; // Assume first unit should be unlocked
                    mod.units.forEach((unit, unitIndex) => {
                        let unitProgress = progressData[unit.id] || {};
                        let isCompleted = unitProgress.is_unit_completed || false;
                        let isLocked = isModuleLocked || (unitIndex !== 0 && !previousUnitCompleted);

                        let lockedClass = isLocked ? "locked" : "";
                        let completionMark = isCompleted ? "✔️" : "";

                        moduleHTML += `
                            <div class="unit ${lockedClass}" data-video-id="${unit.id}" 
                                onclick="${isLocked ? '' : `selectUnit(this, ${modIndex}, null, ${unitIndex})`}">
                                ${unit.title} ${completionMark} ${isLocked ? '<span class="lock-icon">🔒</span>' : ''}
                            </div>
                        `;

                        if (!isCompleted) {
                            allUnitsCompleted = false;
                        }
                        previousUnitCompleted = isCompleted;
                    });
                }

                moduleHTML += `</div>`; // Close unit-list for direct units

                // Render submodules (if any)
                if (hasSubModules) {
                    moduleHTML += `<div class="sub-modules">`;

                    mod.sub_modules.forEach((subModule, subModuleIndex) => {
                        let isSubModuleLocked = isModuleLocked || !previousSubModuleCompleted;

                        // Unlock the first submodule of the first module
                        if (modIndex === 0 && subModuleIndex === 0) {
                            isSubModuleLocked = false;
                        }

                        moduleHTML += `
                            <div class="sub-module submodule-list ${isSubModuleLocked ? 'locked' : ''}" data-sub-module-id="${subModule.id}">
                                <div class="sub-module-title" onclick="toggleSubModule(this)">
                                    ${subModule.title} ${isSubModuleLocked ? '<span class="lock-icon">🔒</span>' : '<span>+</span>'}
                                </div>
                                <div class="unit-list" style="display:none;">
                        `;

                        let previousSubUnitCompleted = true; // Assume first unit of submodule should be unlocked
                        subModule.units.forEach((unit, unitIndex) => {
                            let unitProgress = progressData[unit.id] || {};
                            let isCompleted = unitProgress.is_unit_completed || false;
                            let isLocked = isSubModuleLocked || (unitIndex !== 0 && !previousSubUnitCompleted);

                            let lockedClass = isLocked ? "locked" : "";
                            let completionMark = isCompleted ? "✔️" : "";

                            moduleHTML += `
                                <div class="unit ${lockedClass}" data-video-id="${unit.id}" 
                                    onclick="${isLocked ? '' : `selectUnit(this, ${modIndex}, ${subModuleIndex}, ${unitIndex})`}">
                                    ${unit.title} ${completionMark} ${isLocked ? '<span class="lock-icon">🔒</span>' : ''}
                                </div>
                            `;

                            if (!isCompleted) {
                                allUnitsCompleted = false;
                            }
                            previousSubUnitCompleted = isCompleted;
                        });

                        moduleHTML += `</div></div>`; // Close unit-list and sub-module container

                        // Unlock the next submodule only if all units in the previous submodule are completed
                        previousSubModuleCompleted = subModule.units.every(unit => progressData[unit.id]?.is_unit_completed);
                    });

                    moduleHTML += `</div>`; // Close sub-modules container
                }

                moduleHTML += `</div>`; // Close module container

                container.innerHTML += moduleHTML;

                // Unlock the next module only if all units and submodules of the current module are completed
                previousModuleCompleted = allUnitsCompleted;
            });
        })
        .catch(error => console.error("Error fetching video progress:", error));
}


function setupVideoTracking() {
    let videoPlayer = document.getElementById("video-player");

    // When the video starts playing
    videoPlayer.addEventListener("play", function () {
        let videoId = videoPlayer.getAttribute("data-video-id");
        let currentTime = videoPlayer.currentTime;

        if (videoId) {
            console.log("Video started. Sending progress update.");
            updateVideoProgress(videoId, currentTime, 0);  // Update with 0 progress at start
        }
    });

    // When the video is paused
    videoPlayer.addEventListener("pause", function () {
        let videoId = videoPlayer.getAttribute("data-video-id");
        let currentTime = videoPlayer.currentTime;

        if (videoId) {
            console.log("Video paused. Sending progress update.");
            let progress = (currentTime / videoPlayer.duration) * 100;
            updateVideoProgress(videoId, currentTime, progress);
        }
    });

    // When the video ends
    videoPlayer.addEventListener("ended", function () {
        let videoId = videoPlayer.getAttribute("data-video-id");
        let currentTime = videoPlayer.currentTime;

        if (videoId) {
            console.log("Video ended. Sending final progress update.");
            updateVideoProgress(videoId, currentTime, 100, true);  // 100% completion when ended
        }
    });
}


function updateVideoProgress(videoId, lastWatchedTime, progress, isCompleted = false) {
    console.log("Sending video progress update:", {
        video_id: videoId,
        last_watched_time: lastWatchedTime,
        is_completed: isCompleted || progress >= 90
    });

    fetch("/update-video-progress/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value
        },
        body: JSON.stringify({
            video_id: videoId,
            last_watched_time: lastWatchedTime,
            is_completed: isCompleted || progress >= 90
        })
    })
        .then(response => response.json())
        .then(data => {
            console.log("Progress Updated:", data);

            if (data.is_unit_completed) {
                unlockNextUnit(videoId);
            }
        })
        .catch(error => console.error("Error updating progress:", error));
}


// Toggle visibility of submodules and direct units under a module
function toggleModule(element) {
    let parentModule = element.parentElement;
    let subModules = parentModule.querySelector(".sub-modules");
    let units = parentModule.querySelector(".unit-list");
    let symbol = element.querySelector("span");

    let hasSubModules = subModules !== null;
    let hasUnits = units !== null;

    if (hasSubModules) {
        // Toggle submodules if present
        subModules.style.display = subModules.style.display === "block" ? "none" : "block";
    }

    if (hasUnits) {
        // Toggle direct units under the module
        units.style.display = units.style.display === "block" ? "none" : "block";
    }

    // Update symbol based on expanded/collapsed state
    let isExpanded = (subModules?.style.display === "block" || units?.style.display === "block");
    symbol.textContent = isExpanded ? "-" : "+";
}


// Toggle visibility of units inside a submodule
function toggleSubModule(element) {
    let unitList = element.nextElementSibling;
    let symbol = element.querySelector("span");

    unitList.style.display = unitList.style.display === "block" ? "none" : "block";
    symbol.textContent = unitList.style.display === "block" ? "-" : "+";
}


// Handle selecting a unit
function selectUnit(element, moduleIndex, subModuleIndex = null, unitIndex) {
    currentModule = moduleIndex;
    currentSubModule = subModuleIndex;
    currentUnit = unitIndex;
    updateVideo();
}

// Update the video player when a unit is selected
function updateVideo() {
    let module = modules[currentModule];
    let unit;

    if (currentSubModule !== null && module.sub_modules && module.sub_modules.length > 0) {
        let subModule = module.sub_modules[currentSubModule];
        unit = subModule.units[currentUnit];
        document.getElementById("video-title").innerText = `${module.title} - ${subModule.title}`;
    } else {
        unit = module.units[currentUnit];
        document.getElementById("video-title").innerText = module.title;
    }

    if (!unit) return; // Avoid errors if no unit is found

    let videoPlayer = document.getElementById("video-player");
    let source = videoPlayer.querySelector("source");
    videoPlayer.setAttribute("data-video-id", unit.id);

    let videoIdURL = unit.src  // 🔄 Your Dropbox file ID
    let encodedVideoId = encodeURIComponent(videoIdURL);  // ✅ Encode it properly

    source.src = `/video/${encodedVideoId}/`;  // 🔄 Correctly formatted URL
    videoPlayer.load();  // ✅ Load video dynamically

    document.getElementById("video-name").innerText = unit.title;
    // document.getElementById("video-description").innerText = unit.description || "No description available.";
    document.getElementById("video-description").innerHTML = unit.description.replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/\n/g, "<br>").replace(/\t/g, "&nbsp;&nbsp;&nbsp;&nbsp;").replace(/  /g, " &nbsp;");

    // ✅ Replace Task Button to Prevent Event Duplication
    let oldTaskLink = document.getElementById("task-link");
    let newTaskLink = oldTaskLink.cloneNode(true);
    oldTaskLink.replaceWith(newTaskLink);

    if (unit.task && unit.task.trim() !== "") {
        newTaskLink.setAttribute("data-video-id", unit.id);
        newTaskLink.setAttribute("data-video-name", unit.title);
        newTaskLink.style.display = "inline-block";
    } else {
        newTaskLink.style.display = "none";
    }

    
    let isFetching = false; // Prevent duplicate requests

    newTaskLink.addEventListener("click", function (event) {
        event.preventDefault();
        if (isFetching) return;
        isFetching = true;
    
        let videoId = this.getAttribute("data-video-id");
        let videoName = this.getAttribute("data-video-name") || "task";
    
        fetch(`/download-task/${videoId}/`)
            .then(response => response.ok ? response.blob() : response.json().then(data => { throw new Error(data.error); }))
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = `${videoName}.pdf`; // or use appropriate extension
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
    
                Swal.fire({
                    icon: "success",
                    title: "Download Started!",
                    text: "Your task file is being downloaded.",
                    timer: 2500,
                    showConfirmButton: false
                });
            })
            .catch(error => Swal.fire({
                icon: "error",
                title: "Download Failed",
                text: error.message || "Something went wrong!"
            }))
            .finally(() => isFetching = false);
    });


    // ✅ Replace Feedback Button to Prevent Event Duplication
    let oldFeedbackBtn = document.getElementById("feedback-btn");
    let newFeedbackBtn = oldFeedbackBtn.cloneNode(true);
    oldFeedbackBtn.replaceWith(newFeedbackBtn);

    newFeedbackBtn.setAttribute("data-video-id", unit.id);
    newFeedbackBtn.style.display = "inline-block"; // Always show the button

    // ✅ Add Click Event to Feedback Button
    newFeedbackBtn.addEventListener("click", function (event) {
        event.preventDefault();
        let videoId = this.getAttribute("data-video-id");
        console.log("Feedback Button Clicked - Video ID:", videoId); // ✅ Debug Log

        fetch(`/check-progress/${videoId}/`)
            .then(response => {
                console.log("Raw Response:", response); // ✅ Debug Log
                return response.json();
            })
            .then(data => {
                console.log("API Response Data:", data); // ✅ Debug Log

                if (data.is_completed) {
                    let modal = new bootstrap.Modal(document.getElementById("feedbackModal"));
                    let unitTitleElement = document.getElementById("feedback-unit-title");

                    console.log("Unit Title Element:", unitTitleElement); // ✅ Debug Log

                    if (!unitTitleElement) {
                        Swal.fire({
                            icon: "error",
                            title: "Error",
                            text: "'feedback-unit-title' element not found!",
                        });
                        return;
                    }

                    unitTitleElement.innerText = data.unit_title || "Unknown Unit"; // Ensure data.unit_title exists
                    document.getElementById("feedback-video-id").value = videoId;

                    modal.show();
                } else {
                    Swal.fire({
                        icon: "warning",
                        title: "Watch the Video First",
                        text: "You need to watch the video before submitting feedback!",
                    });
                }
            })
            .catch(error => {
                console.error("Fetch Error:", error); // ✅ Debug Log
                Swal.fire({
                    icon: "error",
                    title: "Something went wrong!",
                    text: "Check the console for details.",
                });
            });
    });

    // ✅ Replace Upload Task Button to Prevent Event Duplication
    let oldUploadBtn = document.getElementById("taskupload-btn");
    let newUploadBtn = oldUploadBtn.cloneNode(true);
    oldUploadBtn.replaceWith(newUploadBtn);

    if (unit.task && unit.task.trim() !== "") {
        newUploadBtn.setAttribute("data-video-id", unit.id);
        newUploadBtn.style.display = "inline-block";
    } else {
        newUploadBtn.style.display = "none";
    }

    // ✅ Add Click Event to Upload Task Button
    newUploadBtn.addEventListener("click", function (event) {
        event.preventDefault();
        let videoId = this.getAttribute("data-video-id");
        console.log("Upload Task Button Clicked - Video ID:", videoId); // ✅ Debug Log

        fetch(`/check-task-downloaded/${videoId}/`)
            .then(response => {
                console.log("Raw Response:", response); // ✅ Debug Log
                return response.json();
            })
            .then(data => {
                console.log("API Response Data:", data); // ✅ Debug Log

                if (data.is_task_downloaded) {
                    let modal = new bootstrap.Modal(document.getElementById("taskUploadModal"));
                    let unitTitleElement = document.getElementById("taskUpload-unit-title");

                    console.log("Unit Title Element:", unitTitleElement); // ✅ Debug Log

                    if (!unitTitleElement) {
                        Swal.fire({
                            icon: "error",
                            title: "Error",
                            text: "'taskUpload-unit-title' element not found!",
                        });
                        return;
                    }

                    unitTitleElement.innerText = data.unit_title || "Unknown Unit"; // Ensure data.unit_title exists
                    document.getElementById("upload-video-id").value = videoId;

                    modal.show();
                } else {
                    Swal.fire({
                        icon: "warning",
                        title: "Task Not Downloaded",
                        text: "You need to download the task first!",
                    });
                }
            })
            .catch(error => {
                console.error("Fetch Error:", error); // ✅ Debug Log
                Swal.fire({
                    icon: "error",
                    title: "Something went wrong!",
                    text: "Check the console for details.",
                });
            });
    });

    console.log("Updated data-video-id:", videoPlayer.getAttribute("data-video-id"));
}


function unlockNextUnit(completedVideoId) {
    let completedUnit = document.querySelector(`.unit[data-video-id="${completedVideoId}"]`);
    if (!completedUnit) return;

    let nextUnit = completedUnit.nextElementSibling;
    if (nextUnit && nextUnit.classList.contains("locked")) {
        nextUnit.classList.remove("locked");
        nextUnit.onclick = function () {
            let modIndex = parseInt(nextUnit.getAttribute("data-module-index"));
            let subModIndex = nextUnit.getAttribute("data-sub-module-index") ? parseInt(nextUnit.getAttribute("data-sub-module-index")) : null;
            let unitIndex = parseInt(nextUnit.getAttribute("data-unit-index"));
            selectUnit(nextUnit, modIndex, subModIndex, unitIndex);
        };
        nextUnit.querySelector(".lock-icon")?.remove(); // Remove lock icon
    }
}


function submitFeedback() {
    let videoId = document.getElementById("feedback-video-id").value;
    let feedbackText = document.getElementById("feedback-text").value;

    if (!feedbackText.trim()) {
        Swal.fire({
            icon: "warning",
            title: "Feedback Required",
            text: "Please enter some feedback before submitting.",
        });
        return;
    }

    fetch(`/submit-feedback/${videoId}/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value
        },
        body: JSON.stringify({
            video_id: videoId,
            feedback: feedbackText
        })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                Swal.fire({
                    icon: "success",
                    title: "Feedback Submitted",
                    text: "Your feedback has been recorded successfully.",
                }).then(() => {
                    let modal = bootstrap.Modal.getInstance(document.getElementById("feedbackModal"));
                    modal.hide();
                    document.getElementById("feedback-text").value = ""; // Clear feedback input
                });
            } else {
                Swal.fire({
                    icon: "error",
                    title: "Submission Failed",
                    text: data.message || "Error submitting feedback!",
                });
            }
        })
        .catch(error => {
            console.error("Fetch Error:", error);
            Swal.fire({
                icon: "error",
                title: "Something went wrong!",
                text: "Please check your internet connection and try again.",
            });
        });
}


document.getElementById('video-player').addEventListener('contextmenu', function (event) {
    event.preventDefault();
});


document.addEventListener("DOMContentLoaded", function () {
    // ✅ Handle Task File Upload
    let uploadForm = document.getElementById("task-upload-form");
    let fileInput = document.getElementById("task-file"); // File input field
    let allowedExtensions = ["pdf", "docx", "txt", "jpg", "png"]; // ✅ Safe file types
    let maxFileSize = 5 * 1024 * 1024; // ✅ Max 5MB file size

    if (uploadForm) {
        uploadForm.addEventListener("submit", function (event) {
            event.preventDefault();
            let formData = new FormData(this);
            let videoId = document.getElementById("upload-video-id")?.value;
            let file = fileInput.files[0];

            if (!videoId) {
                Swal.fire({
                    icon: "error",
                    title: "Invalid Video ID",
                    text: "Something went wrong! Please refresh the page.",
                });
                return;
            }

            // ✅ 1. Check if a file is selected
            if (!file) {
                Swal.fire({
                    icon: "warning",
                    title: "No File Selected",
                    text: "Please select a file before submitting.",
                });
                return;
            }

            // ✅ 2. Validate File Type
            let fileExtension = file.name.split('.').pop().toLowerCase();
            if (!allowedExtensions.includes(fileExtension)) {
                Swal.fire({
                    icon: "error",
                    title: "Invalid File Type",
                    text: "Allowed file types: PDF, DOCX, TXT, JPG, PNG.",
                });
                fileInput.value = ""; // ❌ Clear input
                return;
            }

            // ✅ 3. Validate File Size (Max 5MB)
            if (file.size > maxFileSize) {
                Swal.fire({
                    icon: "error",
                    title: "File Too Large",
                    text: "Maximum allowed file size is 5MB.",
                });
                fileInput.value = ""; // ❌ Clear input
                return;
            }

            // ✅ 4. Rename File (Prevent Malicious Names)
            let sanitizedFilename = file.name.replace(/[^a-zA-Z0-9._-]/g, "_"); // ✅ Remove special chars
            formData.set("file", file, sanitizedFilename);

            // ✅ 5. Secure Fetch API Call
            fetch(`/upload-task/${videoId}/`, {
                method: "POST",
                body: formData,
            })
                .then(response => response.json())
                .then(data => {
                    console.log("Upload Response:", data);

                    if (data.success) {
                        Swal.fire({
                            icon: "success",
                            title: "Task Uploaded!",
                            text: "Your task has been submitted successfully.",
                        }).then(() => {
                            let modal = bootstrap.Modal.getInstance(document.getElementById("taskUploadModal"));
                            modal.hide();
                            uploadForm.reset();
                        });
                    } else {
                        Swal.fire({
                            icon: "warning",
                            title: "Upload Failed",
                            text: data.error || "Error uploading task!",
                        });
                    }
                })
                .catch(error => {
                    console.error("Upload Error:", error);
                    Swal.fire({
                        icon: "error",
                        title: "Something went wrong!",
                        text: "Please check your internet connection and try again.",
                    });
                });
        });
    } else {
        console.error("Error: 'task-upload-form' not found!");
    }
});



const roomName = 'global_room';
console.log("Room Name:", roomName);


fetch("/get-session/", {
    credentials: "include"  // Ensures cookies are sent with the request
})
    .then(response => response.json())
    .then(data => {
        const sessionid = data.sessionid;

        console.log(data);

        const chatSocket = new WebSocket(`ws://127.0.0.1:9000/ws/chat/${roomName}/?sessionid=${sessionid}`);

        chatSocket.onopen = function (event) {
            console.log("WebSocket connected!");
        };

        chatSocket.onmessage = function (event) {

            console.log("Received_messages:", event.data);
            const messageData = JSON.parse(event.data);

            let userId = document.getElementById("user-id").value;
            // Process only messages intended for this user
            console.log(userId)
            console.log(messageData.message.user_id)
            if (messageData.message.user_id == userId) {
                console.log("Received update:", messageData.message.message);
                console.log("Received update type:", messageData.message.value);

                const reason = messageData.message.message;
            
                if (messageData.message.value === "unverified") {
                    Swal.fire({
                        title: "Task Not Verified",
                        text: `${reason}. Please Re-submit it.`,
                        icon: "warning",
                        confirmButtonText: "OK"
                    });
                } else if (messageData.message.value === "verified") {
                    Swal.fire({
                        title: "Task Verified!",
                        text: "Your task has been verified.",
                        icon: "success",
                        confirmButtonText: "OK"
                    }).then((result) => {
                        if (result.isConfirmed) {
                            location.reload(); // Reloads the page when OK is clicked
                        }
                    });
                }
            }

        };

        chatSocket.onerror = function (event) {
            console.error("WebSocket error:", event);
        };

        chatSocket.onclose = function (event) {
            console.log("WebSocket closed:", event);
        };
    })
    .catch(error => {
        console.error("Error fetching session ID:", error);
    });


document.addEventListener("DOMContentLoaded", function () {
    let video = document.getElementById("video-player");
    let lastWatchedTime = 0;  // Stores the last allowed timestamp

    video.addEventListener("timeupdate", function () {
        if (video.currentTime > lastWatchedTime + 2) {
            // 🔴 Block forward seeking by resetting to the last watched time
            video.currentTime = lastWatchedTime;
        } else {
            // ✅ Update last watched time only if user is watching normally
            lastWatchedTime = video.currentTime;
        }
    });

    video.addEventListener("seeking", function () {
        if (video.currentTime > lastWatchedTime) {
            // 🔴 Prevent seeking forward
            video.currentTime = lastWatchedTime;
        }
    });
});
function smoothScroll(target) {
  document.querySelector(target).scrollIntoView({
    behavior: "smooth",
  });
}

function fileuploaderbtn() {
  var fileupload = $("#FileUpload1");
  var filePath = $("#spnFilePath");
  fileupload.change(function () {
    var fileName = $(this).val().split('\\')[$(this).val().split('\\').length - 1];
    filePath.html("Selected File: " + `<b>${fileName}</b>`);
  });
};

function copyText(id) {
  var text = document.getElementById(id).innerText;
  
  navigator.clipboard.writeText(text);
}
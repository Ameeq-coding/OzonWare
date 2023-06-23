function smoothScroll(target) {
  document.querySelector(target).scrollIntoView({
    behavior: "smooth",
  });
}

// function fileuploaderbtn() {
//   var fileupload = $("#FileUpload1");
//   var filePath = $("#spnFilePath");
//   var button = $("#scanButton");
//   button.click(function () {
//     fileupload.click();
//   });
//   fileupload.change(function () {
//     var fileName = $(this).val().split('\\')[$(this).val().split('\\').length - 1];
//     filePath.html("<b>Selected File: </b>" + fileName);
//   });
// };
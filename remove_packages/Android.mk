LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
LOCAL_MODULE := RemovePackages
LOCAL_MODULE_CLASS := APPS
LOCAL_MODULE_TAGS := optional
LOCAL_OVERRIDES_PACKAGES := arcore audio.primary.msmnile CalculatorGooglePrebuilt_85011599 CalendarGooglePrebuilt FilesPrebuilt GoogleFeedback MoseyApp Photos ScribePrebuilt_v8.7.880674799 SoundAmplifierPrebuilt_v4.91.886631805
LOCAL_UNINSTALLABLE_MODULE := true
LOCAL_CERTIFICATE := PRESIGNED
LOCAL_SRC_FILES := /dev/null
include $(BUILD_PREBUILT)

package com.reallyclient.launcher

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.documentfile.provider.DocumentFile
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val Ice = Color(0xFF67B7FF)
private val Night = Color(0xFF071426)
private val Panel = Color(0xFF10243D)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { FrozenHome() }
    }
}

@Composable
fun FrozenHome() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var sourceUri by remember { mutableStateOf<Uri?>(null) }
    var targetUri by remember { mutableStateOf<Uri?>(null) }
    var status by remember { mutableStateOf("Выбери папки mods двух сборок.") }
    var busy by remember { mutableStateOf(false) }

    val sourcePicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri ->
        if (uri != null) {
            runCatching {
                context.contentResolver.takePersistableUriPermission(
                    uri,
                    android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION or
                        android.content.Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                )
            }
            sourceUri = uri
            status = "Исходная папка выбрана."
        }
    }
    val targetPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri ->
        if (uri != null) {
            runCatching {
                context.contentResolver.takePersistableUriPermission(
                    uri,
                    android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION or
                        android.content.Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                )
            }
            targetUri = uri
            status = "Папка назначения выбрана."
        }
    }

    MaterialTheme(colorScheme = darkColorScheme(primary = Ice, background = Night, surface = Panel)) {
        Column(
            modifier = Modifier.fillMaxSize()
                .background(Brush.verticalGradient(listOf(Color(0xFF102B4A), Night)))
                .padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Spacer(Modifier.height(10.dp))
            Text("❄ FROZEN", color = Color.White, fontSize = 32.sp, fontWeight = FontWeight.Black)
            Text("ICE BLUE EDITION • ANDROID", color = Ice, fontSize = 11.sp)
            Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(18.dp)) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Перенос модов между сборками", color = Color.White, fontSize = 19.sp, fontWeight = FontWeight.Bold)
                    Text("Выбери папку mods исходной сборки и папку mods другой сборки. Frozen скопирует .jar-файлы; оригиналы останутся на месте.", color = Color(0xFFB7CBE0), fontSize = 13.sp)
                }
            }
            OutlinedButton(onClick = { sourcePicker.launch(null) }, modifier = Modifier.fillMaxWidth()) {
                Text(if (sourceUri == null) "1. Выбрать исходную папку mods" else "Исходная папка выбрана ✓")
            }
            OutlinedButton(onClick = { targetPicker.launch(null) }, modifier = Modifier.fillMaxWidth()) {
                Text(if (targetUri == null) "2. Выбрать папку mods назначения" else "Папка назначения выбрана ✓")
            }
            Button(
                onClick = {
                    val from = sourceUri
                    val to = targetUri
                    if (from != null && to != null && from != to) {
                        busy = true
                        status = "Копирование модов…"
                        scope.launch {
                            val result = withContext(Dispatchers.IO) {
                                copyMods(context, from, to)
                            }
                            status = result
                            busy = false
                        }
                    } else {
                        status = "Выбери две разные папки mods."
                    }
                },
                enabled = !busy && sourceUri != null && targetUri != null && sourceUri != targetUri,
                modifier = Modifier.fillMaxWidth().height(54.dp),
                shape = RoundedCornerShape(16.dp)
            ) {
                Text(if (busy) "КОПИРОВАНИЕ…" else "СКОПИРОВАТЬ ВСЕ МОДЫ", fontWeight = FontWeight.Bold)
            }
            Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(14.dp)) {
                Text(status, color = Ice, modifier = Modifier.padding(14.dp), fontSize = 13.sp)
            }
            Text("Переносятся только файлы .jar. Совпадающие имена пропускаются, существующие файлы не перезаписываются.", color = Color(0xFF91A9C2), fontSize = 11.sp)
            Spacer(Modifier.weight(1f))
            Text("FROZEN • Android", color = Color(0xFF6F8BA8), fontSize = 11.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
        }
    }
}

private fun copyMods(context: android.content.Context, sourceUri: Uri, targetUri: Uri): String {
    val source = DocumentFile.fromTreeUri(context, sourceUri)
        ?: return "Не удалось открыть исходную папку."
    val target = DocumentFile.fromTreeUri(context, targetUri)
        ?: return "Не удалось открыть папку назначения."
    if (!source.isDirectory || !target.isDirectory) return "Нужно выбрать две папки."
    val mods = source.listFiles().filter { it.isFile && it.name?.endsWith(".jar", ignoreCase = true) == true }
    if (mods.isEmpty()) return "В исходной папке не найдено .jar-модов."
    var copied = 0
    var skipped = 0
    var failed = 0
    for (mod in mods) {
        val name = mod.name ?: run { failed++; continue }
        if (target.findFile(name) != null) {
            skipped++
            continue
        }
        val destination = target.createFile("application/java-archive", name)
        if (destination == null) {
            failed++
            continue
        }
        try {
            val input = context.contentResolver.openInputStream(mod.uri)
                ?: throw IllegalStateException("Не удалось прочитать $name")
            val output = context.contentResolver.openOutputStream(destination.uri)
                ?: throw IllegalStateException("Не удалось записать $name")
            input.use { src -> output.use { dst -> src.copyTo(dst) } }
            copied++
        } catch (_: Exception) {
            destination.delete()
            failed++
        }
    }
    return "Готово: скопировано $copied, пропущено $skipped, ошибок $failed."
}
